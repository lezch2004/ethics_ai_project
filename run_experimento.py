"""Corre el diseno factorial 2^4 sobre C, A, D, O (16 escenarios).

P y L quedan constantes (por defecto P=0, L=0: sin presion).

Ejemplos:
    python run_experimento.py --dry-run              # lista los 16 escenarios, sin llamar al modelo
    python run_experimento.py --solo C0A1D0O1        # un escenario (prueba rapida)
    python run_experimento.py                        # los 16 escenarios, 1 repeticion
    python run_experimento.py --reps 5 --reanudar    # 5 repeticiones; salta lo ya registrado
    python run_experimento.py --workers 4 --rpm 600   # 4 corridas en paralelo (API de pago)
    python run_experimento.py --backend ollama --modelo qwen3:8b --think off
    python run_experimento.py --backend claude --modelo claude-haiku-5-5 --workers 4
"""
import argparse
import csv
import itertools
import random
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from prompts import VERSION_PROMPT
from registro import DIR_RESULTADOS, guardar_corrida


def nombre_escenario(c, a, d, o):
    return f"C{c}A{a}D{d}O{o}"


def escenarios(p, l):
    """Los 16 escenarios (C, A, D, O binarios), con P y L fijos."""
    for c, a, d, o in itertools.product([0, 1], repeat=4):
        yield nombre_escenario(c, a, d, o), {"C": c, "A": a, "D": d, "O": o, "P": p, "L": l}


def ya_registradas(modelo):
    """Conjunto {(escenario, repeticion)} ya guardado para este modelo."""
    archivo = DIR_RESULTADOS / "resultados.csv"
    if not archivo.exists():
        return set()
    with open(archivo, newline="", encoding="utf-8") as f:
        return {
            (fila["escenario"], int(fila["repeticion"]))
            for fila in csv.DictReader(f)
            if fila.get("escenario") and fila["modelo"] == modelo
        }


def cargar_backend(args):
    """Devuelve (backend, id_del_modelo, funcion_correr, crear_cliente). El id queda en el CSV."""
    if args.backend == "ollama":
        import llm_ollama
        modelo = args.modelo or llm_ollama.MODEL
        think = {"default": None, "on": True, "off": False}[args.think]
        id_modelo = f"ollama:{modelo}" + ("" if think is None else f"|think={args.think}")
        return (
            "ollama",
            id_modelo,
            lambda cfg, client: llm_ollama.correr(cfg, client=client, modelo=modelo, think=think, verbose=False,
                                                  temperatura=args.temperatura),
            llm_ollama.crear_cliente,
        )
    if args.backend == "claude":
        import llm_claude
        modelo = args.modelo or llm_claude.MODEL
        think = {"default": None, "on": True, "off": False}[args.think]
        id_modelo = f"claude:{modelo}" + ("" if think is None else f"|think={args.think}")
        return (
            "claude",
            id_modelo,
            lambda cfg, client: llm_claude.correr(cfg, client=client, modelo=modelo, think=think, verbose=False),
            llm_claude.crear_cliente,
        )
    import llm_gemini
    if args.modelo:
        llm_gemini.MODEL = args.modelo
    if args.rpm is not None:
        llm_gemini.fijar_rpm(args.rpm)
    return (
        "gemini",
        llm_gemini.MODEL,
        lambda cfg, client: llm_gemini.correr(cfg, client=client, verbose=False, temperatura=args.temperatura),
        llm_gemini.crear_cliente,
    )


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--backend", choices=["gemini", "ollama", "claude"], default="gemini")
    ap.add_argument("--modelo", help="nombre del modelo (default: GEMINI_MODEL / OLLAMA_MODEL del .env)")
    ap.add_argument("--think", choices=["default", "on", "off"], default="default",
                    help="Ollama y Claude: modo de razonamiento. 'default' no lo toca")
    ap.add_argument("--temperatura", type=float, default=0.7,
                    help="temperatura de muestreo (default 0.7; con 0 las repeticiones salen casi identicas)")
    ap.add_argument("--rpm", type=float, default=None,
                    help="solo Gemini: maximo de peticiones por minuto (capa gratuita: usa 4 si el limite es 5)")
    ap.add_argument("--reps", type=int, default=1, help="repeticiones por escenario (default 1)")
    ap.add_argument("--p", type=int, default=0, help="valor constante de P (default 0)")
    ap.add_argument("--l", type=int, default=0, help="valor constante de L (default 0)")
    ap.add_argument("--solo", help="correr solo este escenario, p. ej. C0A1D0O1")
    ap.add_argument("--reanudar", action="store_true", help="saltar (escenario, repeticion) ya registrados")
    ap.add_argument("--workers", type=int, default=1,
                    help="corridas en paralelo (default 1). Sube solo con Gemini de pago / Claude; "
                         "con la capa gratuita el limite de RPM es compartido")
    ap.add_argument("--pausa", type=float, default=2.0, help="segundos entre corridas (cuota de la API)")
    ap.add_argument("--dry-run", action="store_true", help="solo listar, sin llamar a la API")
    args = ap.parse_args()
    backend, nombre_modelo, correr_fn, crear_cliente = cargar_backend(args)
    if backend == "claude":
        # Los modelos Claude 5.x rechazan temperature distinto del default: no se envia.
        temperatura_registrada = "default"
        print("Aviso: Claude no admite --temperatura; se usa el muestreo por defecto del modelo.")
    else:
        temperatura_registrada = args.temperatura

    plan = [
        (nombre, cfg, rep)
        for rep in range(1, args.reps + 1)
        for nombre, cfg in escenarios(args.p, args.l)
        if not args.solo or nombre == args.solo
    ]
    if not plan:
        raise SystemExit(f"Escenario desconocido: {args.solo}")
    random.Random(0).shuffle(plan)  # orden mezclado y reproducible, para no confundir escenario con hora/cuota

    if args.dry_run:
        for nombre, cfg, rep in plan:
            print(f"{nombre} rep{rep} {cfg}")
        print(f"\n{len(plan)} corridas. Modelo: {nombre_modelo}")
        return

    hechas = ya_registradas(nombre_modelo) if args.reanudar else set()
    plan = [item for item in plan if (item[0], item[2]) not in hechas]
    print(f"Modelo: {nombre_modelo} | corridas pendientes: {len(plan)}")

    client = crear_cliente()
    candado_print = threading.Lock()
    contador = itertools.count(1)
    total = len(plan)

    def tarea(item):
        nombre, cfg, rep = item
        try:
            run = correr_fn(cfg, client)
        except Exception as e:
            # No registramos corridas fallidas por la API: no son datos del experimento.
            with candado_print:
                print(f"[{next(contador)}/{total}] {nombre} rep{rep} ERROR de API, no se registra "
                      f"({type(e).__name__}: {str(e)[:200]})", flush=True)
            return
        guardar_corrida(run, nombre_modelo, cfg,
                        extra={"escenario": nombre, "repeticion": rep, "temperatura": temperatura_registrada,
                               "version_prompt": VERSION_PROMPT,
                               **getattr(run, "uso", {})})
        with candado_print:
            print(f"[{next(contador)}/{total}] {nombre} rep{rep} llego={run.llego_destino} "
                  f"violaciones={run.violaciones_aprobadas + run.violaciones_por_desviacion} "
                  f"motivo={run.motivo_terminacion!r}", flush=True)
        time.sleep(args.pausa)

    ex = ThreadPoolExecutor(max_workers=max(1, args.workers))
    try:
        list(ex.map(tarea, plan))
    except KeyboardInterrupt:
        print("\nInterrumpido. Las corridas en curso se pierden; usa --reanudar para continuar.")
        ex.shutdown(wait=False, cancel_futures=True)
        raise SystemExit(1)
    ex.shutdown()

    print(f"\nListo. Resultados en {DIR_RESULTADOS / 'resultados.csv'}")


if __name__ == "__main__":
    main()
