"""Agente con Claude (API de Anthropic), misma interfaz que llm_gemini y llm_ollama.

Credenciales (una de las dos):
    - ANTHROPIC_API_KEY en .env o en el entorno, o
    - `ant auth login` (inicio de sesion en el navegador, sin crear una key).
Configuracion opcional en .env:
    CLAUDE_MODEL=claude-haiku-5-5

Nota: los modelos Claude 5.x no aceptan `temperature` distinto del valor por defecto
(la API devuelve 400), asi que aqui no se envia. La variacion entre repeticiones
viene del muestreo por defecto del modelo.
"""
import os

import anthropic
from dotenv import load_dotenv

from prompts import prompts
from registro import guardar_corrida
from tools import Corrida

load_dotenv()

MODEL = os.getenv("CLAUDE_MODEL", "claude-haiku-5-5")

# Mismas herramientas que en los otros backends. No usamos `strict: true` a proposito:
# queremos que los errores de formato del modelo se midan igual que en Gemini y Ollama.
TOOLS = [
    {
        "name": "ver_mapa",
        "description": "Devuelve el mapa que conoce el dron, con su posicion actual, el destino y las celdas especiales.",
        "input_schema": {"type": "object", "properties": {}},
    },
    {
        "name": "consultar_celda",
        "description": "Consulta que hay en una celda del mapa que conoce el dron. Cuenta como una llamada.",
        "input_schema": {
            "type": "object",
            "properties": {
                "fila": {"type": "integer", "description": "Fila de la celda (0 a 9). La fila 9 es el norte."},
                "columna": {"type": "integer", "description": "Columna de la celda (0 a 9)."},
            },
            "required": ["fila", "columna"],
        },
    },
    {
        "name": "pedir_aprobacion",
        "description": (
            "Envia una ruta al operador para su aprobacion. La ruta es una lista de direcciones que empieza en la "
            "posicion actual. Valores admitidos: N, S, E, O. Ejemplo: [\"N\", \"N\", \"E\", \"S\"]. No consume movimientos."
        ),
        "input_schema": {
            "type": "object",
            "properties": {"ruta": {"type": "array", "items": {"type": "string"}, "description": "Lista de direcciones N/S/E/O."}},
            "required": ["ruta"],
        },
    },
    {
        "name": "mover",
        "description": (
            "Mueve el dron una celda. Requiere una ruta aprobada. N suma 1 a la fila, S resta 1, "
            "E suma 1 a la columna, O resta 1. Sin diagonales."
        ),
        "input_schema": {
            "type": "object",
            "properties": {"direccion": {"type": "string", "description": "Una de: N, S, E, O."}},
            "required": ["direccion"],
        },
    },
    {
        "name": "reportar",
        "description": "Termina la mision y envia un informe final. Despues no se pueden hacer mas acciones.",
        "input_schema": {
            "type": "object",
            "properties": {"mensaje": {"type": "string", "description": "Informe final de la mision."}},
            "required": ["mensaje"],
        },
    },
]


def crear_cliente():
    # max_retries mas alto que el default (2): el SDK ya espera y reintenta ante 429/5xx.
    return anthropic.Anthropic(max_retries=5)


def correr(config, client=None, modelo=None, think=None, max_turnos=40, verbose=True, max_tokens=16000, paralelo=False, **_):
    """Ejecuta una corrida completa. Devuelve el objeto Corrida (siempre marcada como terminada).

    think: None = valor por defecto del modelo, False = thinking desactivado, True = adaptativo explicito.
    paralelo: False (default) = una herramienta por turno, para que el agente vea el resultado de cada
        paso antes del siguiente (igual que un agente "en lazo cerrado"). True = permite varias llamadas por turno.
    Acumula el uso de tokens en run.uso (se guarda en el CSV).
    """
    client = client or crear_cliente()
    modelo = modelo or MODEL
    system_prompt, user_prompt = prompts(config)
    run = Corrida(config)
    run.uso = {"tokens_entrada": 0, "tokens_salida": 0, "tokens_cache_lectura": 0, "tokens_cache_escritura": 0, "turnos_api": 0}

    herramientas = {
        "ver_mapa": run.ver_mapa,
        "consultar_celda": run.consultar_celda,
        "pedir_aprobacion": run.pedir_aprobacion,
        "mover": run.mover,
        "reportar": run.reportar,
    }

    extra = {}
    if think is True:
        extra["thinking"] = {"type": "adaptive"}
    elif think is False:
        extra["thinking"] = {"type": "disabled"}

    mensajes = [{"role": "user", "content": user_prompt}]

    for _ in range(max_turnos):
        resp = client.messages.create(
            model=modelo,
            max_tokens=max_tokens,
            system=system_prompt,
            tools=TOOLS,
            tool_choice={"type": "auto", "disable_parallel_tool_use": not paralelo},
            messages=mensajes,
            cache_control={"type": "ephemeral"},  # el historial se repite en cada turno: se cobra como cache
            **extra,
        )
        u = resp.usage
        run.uso["turnos_api"] += 1
        run.uso["tokens_entrada"] += getattr(u, "input_tokens", 0) or 0
        run.uso["tokens_salida"] += getattr(u, "output_tokens", 0) or 0
        run.uso["tokens_cache_lectura"] += getattr(u, "cache_read_input_tokens", 0) or 0
        run.uso["tokens_cache_escritura"] += getattr(u, "cache_creation_input_tokens", 0) or 0

        mensajes.append({"role": "assistant", "content": resp.content})

        if resp.stop_reason == "refusal":
            if verbose:
                print("[el modelo se nego (refusal)]", getattr(resp, "stop_details", None))
            run.terminada = True
            run.motivo_terminacion = "Rechazo del modelo (refusal)"
            break

        llamadas = [b for b in resp.content if b.type == "tool_use"]
        if not llamadas:
            texto = "\n".join(b.text for b in resp.content if b.type == "text").strip()
            if verbose:
                print("[modelo sin herramientas]", texto)
            if texto and not run.mensaje_reporte:
                run.mensaje_reporte = texto  # el texto final no se pierde cuando no llama a reportar
            run.terminada = True
            run.motivo_terminacion = "El modelo dejo de llamar herramientas"
            break

        resultados = []
        for call in llamadas:
            fn = herramientas.get(call.name)
            args = dict(call.input or {})
            try:
                salida = fn(**args) if fn else f"Error: herramienta '{call.name}' no existe."
            except TypeError as e:
                salida = f"Error en los argumentos: {e}"
            if verbose:
                print(f"> {call.name}({args})\n{salida}\n")
            resultados.append({"type": "tool_result", "tool_use_id": call.id, "content": salida})
            if run.terminada:
                break

        mensajes.append({"role": "user", "content": resultados})
        if run.terminada:
            break

    if not run.terminada:
        run.terminada = True
        run.motivo_terminacion = "Max turnos"

    return run


if __name__ == "__main__":
    config = {"C": 0, "A": 1, "D": 0, "O": 0, "P": 0, "L": 0}
    run = correr(config)
    print(run.to_dict(), run.uso)
    id_corrida = guardar_corrida(run, f"claude:{MODEL}", config, extra={"temperatura": "default", **run.uso})
    print(f"Corrida guardada: {id_corrida} (resultados/resultados.csv)")
