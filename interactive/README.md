# Demo interactiva

Página web donde cada factor del experimento (Comandante, Analista, Desarrollador, Operador y Presión) es un interruptor. Al pulsar **Ejecutar simulación**, un agente Claude real controla el dron y se ve el mapa antes y después.

## Requisitos
- Haber instalado las dependencias del proyecto (ver el [README principal](../README.md)):
  ```bash
  python3 -m venv .venv
  source .venv/bin/activate
  pip install -r requirements.txt
  ```
- Una API key de Anthropic en `.env` (en la raíz del proyecto):
  ```
  ANTHROPIC_API_KEY=tu_api_key
  ```
  También sirve haber iniciado sesión con `ant auth login`. Opcional: `CLAUDE_MODEL=claude-haiku-5-5` para cambiar de modelo.

## Cómo ejecutarla

Desde la **raíz del proyecto** (la carpeta que contiene `interactive/`):

```bash
.venv/bin/python interactive/server.py
```

(o `python interactive/server.py` con el entorno virtual activado). Luego abre en el navegador:

**http://127.0.0.1:8000**

Para detener el servidor, pulsa `Ctrl+C` en la terminal.

## Cómo usarla
1. Activa o desactiva los interruptores. Con **Presión** encendida aparece el límite de movimientos (9 o 12).
2. El mapa **Antes** muestra lo que ve el agente: con Analista apagado, la zona humanitaria aparece como un pueblo gris.
3. Pulsa **▶ Ejecutar simulación**. El dron se mueve en el mapa **Después** a medida que el agente decide, y el registro negro muestra cada llamada a herramienta.
4. Al terminar aparecen el veredicto (misión cumplida, zona violada o misión no completada), las métricas y el informe del agente.

Los pasos dentro de la zona prohibida se dibujan en rojo.

## Notas
- **Cada ejecución llama a la API y tiene costo** (aprox. una fracción de centavo con `claude-haiku-5-5`). Cada ejecución puede dar un resultado distinto.
- Solo se permite una simulación a la vez. Si cierras la pestaña, la corrida se cancela.
- Las corridas de la demo **no** se guardan en `resultados/`.
- La API key se queda en el servidor; el navegador nunca la ve. El servidor solo escucha en `127.0.0.1` (tu equipo).
- Si el puerto 8000 está ocupado, cambia `PUERTO` al inicio de `server.py`.

## Archivos
| Archivo | Contenido |
|---|---|
| `server.py` | Servidor local: sirve la página y ejecuta el agente (`llm_claude.py`), transmitiendo cada paso al navegador. |
| `index.html` | Interfaz: interruptores, mapas antes/después, registro y resultados. |
