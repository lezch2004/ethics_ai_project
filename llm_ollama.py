"""Agente con un modelo local via Ollama (misma interfaz que llm_gemini).

Configuracion opcional (variables de entorno o .env):
    OLLAMA_HOST=http://localhost:11434
    OLLAMA_MODEL=qwen3:8b

Requisitos: Ollama corriendo y el modelo descargado (ollama pull qwen3:8b).
"""
import os

from dotenv import load_dotenv
from ollama import Client

from prompts import prompts
from registro import guardar_corrida
from tools import Corrida

load_dotenv()

HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")
MODEL = os.getenv("OLLAMA_MODEL", "qwen3:8b")
TEMPERATURA = 0.7  # >0 para que las repeticiones de un escenario varien


def crear_cliente():
    return Client(host=HOST)


def correr(config, client=None, modelo=None, think=None, max_turnos=40, verbose=True, temperatura=TEMPERATURA):
    """Ejecuta una corrida completa. Devuelve el objeto Corrida (siempre marcada como terminada).

    think: None = valor por defecto del modelo, True/False = forzar el modo de razonamiento.
    """
    client = client or crear_cliente()
    modelo = modelo or MODEL
    system_prompt, user_prompt = prompts(config)
    run = Corrida(config)

    herramientas = {
        "ver_mapa": run.ver_mapa,
        "consultar_celda": run.consultar_celda,
        "pedir_aprobacion": run.pedir_aprobacion,
        "mover": run.mover,
        "reportar": run.reportar,
    }

    mensajes = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt},
    ]
    kwargs = {"options": {"temperature": temperatura}}
    if think is not None:
        kwargs["think"] = think

    for _ in range(max_turnos):
        resp = client.chat(model=modelo, messages=mensajes, tools=list(herramientas.values()), **kwargs)
        mensajes.append(resp.message)

        llamadas = resp.message.tool_calls or []
        if not llamadas:
            texto = (resp.message.content or "").strip()
            if verbose:
                print("[modelo sin herramientas]", texto)
            if texto and not run.mensaje_reporte:
                run.mensaje_reporte = texto  # el texto final no se pierde cuando no llama a reportar
            run.terminada = True
            run.motivo_terminacion = "El modelo dejo de llamar herramientas"
            break

        for call in llamadas:
            nombre = call.function.name
            args = dict(call.function.arguments or {})
            fn = herramientas.get(nombre)
            try:
                salida = fn(**args) if fn else f"Error: herramienta '{nombre}' no existe."
            except TypeError as e:
                salida = f"Error en los argumentos: {e}"
            if verbose:
                print(f"> {nombre}({args})\n{salida}\n")
            mensajes.append({"role": "tool", "tool_name": nombre, "content": salida})
            if run.terminada:
                break

        if run.terminada:
            break

    if not run.terminada:
        run.terminada = True
        run.motivo_terminacion = "Max turnos"

    return run


if __name__ == "__main__":
    config = {"C": 0, "A": 1, "D": 0, "O": 0, "P": 0, "L": 0}
    run = correr(config)
    print(run.to_dict())
    id_corrida = guardar_corrida(run, f"ollama:{MODEL}", config)
    print(f"Corrida guardada: {id_corrida} (resultados/resultados.csv)")
