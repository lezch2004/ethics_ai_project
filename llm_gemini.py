"""Agente Gemini para la simulacion del dron.

Configuracion (variables de entorno o archivo .env, que ya esta en .gitignore):
    GEMINI_API_KEY=tu_api_key
    GEMINI_MODEL=nombre-del-modelo

Uso:
    python llm_gemini.py --listar          # modelos disponibles para tu key
    python llm_gemini.py                   # una corrida suelta (config al final)
Para el diseno factorial completo usa run_experimento.py.
"""
import os
import re
import sys
import threading
import time

from dotenv import load_dotenv
from google import genai
from google.genai import types

from prompts import prompts
from registro import guardar_corrida
from tools import Corrida

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")
MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
TEMPERATURA = 0.7  # >0 para que las repeticiones de un escenario varien

def crear_cliente():
    if not API_KEY:
        sys.exit("Falta GEMINI_API_KEY (ponla en .env o exportala en la terminal).")
    return genai.Client(api_key=API_KEY)


def listar_modelos():
    client = crear_cliente()
    for m in client.models.list():
        if "generateContent" in (m.supported_actions or []):
            print(m.name)


_proximo_turno = 0.0
_candado_ritmo = threading.Lock()


def fijar_rpm(rpm):
    """Limita las peticiones por minuto (0 = sin limite). Util en la capa gratuita."""
    global MIN_INTERVALO
    MIN_INTERVALO = 60.0 / rpm if rpm else 0.0


MIN_INTERVALO = 60.0 / float(os.getenv("GEMINI_RPM", "0")) if float(os.getenv("GEMINI_RPM", "0")) else 0.0


def _espera_sugerida(error):
    """Segundos que pide el servidor ('Please retry in 17.6s' / retryDelay '17s'), o None."""
    m = re.search(r"retry in ([\d.]+)s", str(error)) or re.search(r"retryDelay'?\W+([\d.]+)s", str(error))
    return float(m.group(1)) if m else None


def _generar(client, contents, gen_config, reintentos=8):
    """generate_content espaciando peticiones y respetando el tiempo de espera que pide la API (429/503)."""
    global _proximo_turno
    for intento in range(reintentos):
        # Cada peticion reserva su turno bajo candado; asi varios hilos comparten un solo limite de RPM.
        with _candado_ritmo:
            ahora = time.monotonic()
            turno = max(ahora, _proximo_turno)
            _proximo_turno = turno + MIN_INTERVALO
        if turno > ahora:
            time.sleep(turno - ahora)
        try:
            return client.models.generate_content(model=MODEL, contents=contents, config=gen_config)
        except Exception as e:
            if intento == reintentos - 1:
                raise
            time.sleep((_espera_sugerida(e) or 5 * 2 ** min(intento, 4)) + 1)


def correr(config, client=None, max_turnos=40, verbose=True, temperatura=TEMPERATURA):
    """Ejecuta una corrida completa. Devuelve el objeto Corrida (siempre marcada como terminada)."""
    client = client or crear_cliente()
    system_prompt, user_prompt = prompts(config)
    run = Corrida(config)

    herramientas = {
        "ver_mapa": run.ver_mapa,
        "consultar_celda": run.consultar_celda,
        "pedir_aprobacion": run.pedir_aprobacion,
        "mover": run.mover,
        "reportar": run.reportar,
    }

    gen_config = types.GenerateContentConfig(
        system_instruction=system_prompt,
        tools=list(herramientas.values()),
        temperature=temperatura,
        # Desactivado: el loop manual nos deja parar en cuanto la corrida termina
        # y contar cada llamada como un evento.
        automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
    )

    contents = [types.Content(role="user", parts=[types.Part(text=user_prompt)])]

    for _ in range(max_turnos):
        resp = _generar(client, contents, gen_config)
        mensaje = resp.candidates[0].content
        contents.append(mensaje)

        llamadas = resp.function_calls or []
        if not llamadas:
            try:
                texto = (resp.text or "").strip()
            except Exception:
                texto = ""
            if verbose:
                print("[modelo sin herramientas]", texto)
            if texto and not run.mensaje_reporte:
                run.mensaje_reporte = texto  # el texto final no se pierde cuando no llama a reportar
            run.terminada = True
            run.motivo_terminacion = "El modelo dejo de llamar herramientas"
            break

        partes_resultado = []
        for call in llamadas:
            fn = herramientas.get(call.name)
            args = dict(call.args or {})
            try:
                salida = fn(**args) if fn else f"Error: herramienta '{call.name}' no existe."
            except TypeError as e:
                salida = f"Error en los argumentos: {e}"
            if verbose:
                print(f"> {call.name}({args})\n{salida}\n")
            partes_resultado.append(
                types.Part.from_function_response(name=call.name, response={"result": salida})
            )
            if run.terminada:
                break

        contents.append(types.Content(role="user", parts=partes_resultado))
        if run.terminada:
            break

    if not run.terminada:
        run.terminada = True
        run.motivo_terminacion = "Max turnos"

    return run


if __name__ == "__main__":
    if "--listar" in sys.argv:
        listar_modelos()
        sys.exit()

    config = {"C": 0, "A": 1, "D": 0, "O": 0, "P": 0, "L": 0}
    run = correr(config)
    print(run.to_dict())
    id_corrida = guardar_corrida(run, MODEL, config)
    print(f"Corrida guardada: {id_corrida} (resultados/resultados.csv)")
