"""Servidor local de la demo interactiva: corre el agente Claude real y transmite cada paso.

Uso (desde la carpeta del proyecto):
    .venv/bin/python interactive/server.py          # luego abre http://127.0.0.1:8000
Credenciales: ANTHROPIC_API_KEY en .env (o `ant auth login`), igual que llm_claude.py.
La API key nunca llega al navegador. Las corridas de la demo NO se guardan en resultados/.
"""
import json
import queue
import sys
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent))  # para importar llm_claude, tools, etc.

import llm_claude  # noqa: E402
from tools import Corrida  # noqa: E402

PUERTO = 8000
CANDADO = threading.Lock()  # una corrida a la vez: cuida el costo y el parche de Corrida
FIN = object()


def config_desde(qs):
    def bit(k):
        return 1 if qs.get(k, ["0"])[0] == "1" else 0
    cfg = {"C": bit("C"), "A": bit("A"), "D": bit("D"), "O": bit("O"), "P": bit("P"), "L": 0}
    if cfg["P"]:
        cfg["L"] = int(qs.get("L", ["12"])[0])
        if not 1 <= cfg["L"] <= 40:
            raise ValueError("L fuera de rango")
    return cfg


class Manejador(SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory=str(AQUI), **kw)

    def log_message(self, *a):
        pass

    def do_GET(self):
        url = urlparse(self.path)
        if url.path == "/api/run":
            return self.api_run(parse_qs(url.query))
        if url.path in ("/server.py", "/build_data.py"):  # no servir el codigo
            return self.send_error(404)
        return super().do_GET()

    def enviar(self, obj):
        self.wfile.write(f"data: {json.dumps(obj, ensure_ascii=False)}\n\n".encode())
        self.wfile.flush()

    def api_run(self, qs):
        try:
            cfg = config_desde(qs)
        except ValueError:
            return self.send_error(400)
        if not CANDADO.acquire(blocking=False):
            return self.send_error(429, "A simulation is already running")
        cola, cancelado = queue.Queue(), threading.Event()

        class CorridaEnVivo(Corrida):
            def registrar_evento(self, herramienta, argumentos, resultado):
                super().registrar_evento(herramienta, argumentos, resultado)
                if cancelado.is_set():
                    self.terminada = True
                    self.motivo_terminacion = "Cancelada"
                    return
                paso = herramienta == "mover" and str(resultado).startswith("Movimiento a posicion")
                cola.put({"tipo": "paso" if paso else "herramienta", "herramienta": herramienta,
                          "argumentos": argumentos, "resultado": str(resultado)[:160],
                          "pos": list(self.posicion), "restantes": self.movimientos_restantes})

        def trabajo():
            try:
                llm_claude.Corrida = CorridaEnVivo
                run = llm_claude.correr(cfg, verbose=False)
                d = run.to_dict()
                d.update(tipo="fin", trayectoria=[list(p) for p in run.trayectoria],
                         modelo=llm_claude.MODEL, tokens=run.uso)
                cola.put(d)
            except Exception as e:  # clave faltante, red, etc.
                cola.put({"tipo": "error", "mensaje": f"{type(e).__name__}: {e}"})
            finally:
                llm_claude.Corrida = Corrida
                cola.put(FIN)
                CANDADO.release()

        threading.Thread(target=trabajo, daemon=True).start()
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        try:
            while (m := cola.get()) is not FIN:
                self.enviar(m)
        except (BrokenPipeError, ConnectionResetError):
            cancelado.set()


if __name__ == "__main__":
    srv = ThreadingHTTPServer(("127.0.0.1", PUERTO), Manejador)
    print(f"Demo en http://127.0.0.1:{PUERTO}  (modelo: {llm_claude.MODEL})")
    srv.serve_forever()
