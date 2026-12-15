# Transcript: construcción de la demo interactiva

Fecha: 2026-12-15 · Herramienta: Claude Code (modelo Sonnet 5.5) · Proyecto: experimento del dron con agente LLM

Los mensajes del usuario van textuales. Las respuestas del asistente están resumidas; las llamadas a herramientas se describen en una línea.

---

## 1. Usuario

> For this project I want to generate an interactive demo. The idea is to show each factor as a swich button. Also, there hsould be a button to execute the simulation and see the results (the map before and after). The design should be simple but easy to understand. Generate this webapp under a new folder called interactive

### Asistente (trabajo)
- Leyó `README.md`, `world.py`, `prompts.py`, `tools.py` y `resultados/resultados.csv` para entender los factores (C, A, D, O, P, L), el mapa 10x10 y las métricas.
- Revisó las 197 corridas registradas por configuración (todas con Claude Haiku 5.5; P=0, P=1/L=12, P=1/L=9).
- Decisión: como no se puede llamar a un LLM desde el navegador sin exponer una API key, la primera versión **reproduce corridas reales** guardadas en el CSV.
- Creó `interactive/build_data.py` (genera `data.js` con 48 configuraciones y 146 corridas).
- Un intento de crear `index.html` y arrancar un servidor local en una sola orden fue **denegado** por el clasificador de permisos. El asistente comprobó que `index.html` no se había escrito y lo creó con la herramienta de escritura, sin lanzar ningún servidor.
- `index.html`: cinco interruptores con descripción de apagado/encendido, selector de límite (9 o 12) cuando la presión está activa, mapas "Antes" y "Después" en SVG, animación del recorrido, veredicto (misión cumplida, zona violada, no completada), métricas e informe del agente.
- Verificó solo la sintaxis del JavaScript con `node --check`.

### Asistente (respuesta final)
Indicó que la demo estaba en `interactive/`, que no se había abierto en un navegador, que no se arrancó servidor, y que eran reproducciones de corridas reales y no ejecuciones en vivo.

---

## 2. Usuario

> Use a live LLM.

### Asistente (trabajo)
- Leyó `llm_claude.py` y `run_experimento.py`. Decisión: un backend local que reutiliza `llm_claude.correr`, para que la API key no llegue al navegador.
- Creó `interactive/server.py` (biblioteca estándar): sirve la página, expone `/api/run` con Server-Sent Events, parchea temporalmente `llm_claude.Corrida` con una subclase que emite cada evento, permite una corrida a la vez, cancela si se cierra la pestaña, escucha solo en `127.0.0.1:8000`, no guarda en `resultados/` y no sirve su propio código.
- Eliminó `data.js` y `build_data.py` (ya sin uso).
- Reescribió el script de `index.html` para usar `EventSource`, dibujar cada paso al llegar, mostrar un registro de llamadas a herramientas y manejar errores.
- Confirmó que había `ANTHROPIC_API_KEY` en `.env` (sin mostrarla) y que las dependencias importaban.
- Prueba: una corrida real en proceso (sin servidor) con el mismo parche. Resultado: 17 eventos, el dron llegó al destino; 36 tokens de entrada, 1355 de salida, 52284 de caché leída y 4530 de caché escrita, 17 turnos. (Un primer intento falló porque `timeout` no existe en macOS; se repitió sin él.)

### Asistente (respuesta final)
Explicó cómo ejecutar el servidor, que la clave se queda en el servidor, el costo aproximado, la limitación de una corrida a la vez y que la página ya no funciona abierta como archivo.

---

## 3. Usuario

> Include a README inside of interactive to execute this

### Asistente (trabajo)
- Creó `interactive/README.md` con requisitos, comando de ejecución (`.venv/bin/python interactive/server.py`, luego http://127.0.0.1:8000), uso de la interfaz, notas (costo, una corrida a la vez, no se guardan resultados, cambio de puerto) y tabla de archivos.

### Asistente (respuesta final)
Resumió el contenido del README y aclaró que lo escribió a partir del código sin ejecutar el servidor.

---

## 4. Usuario

> Generate the transcript of this conversation and store it in the ai-log folder

### Asistente (trabajo)
- Comprobó que `ai-log/` existía (vacía) y escribió este archivo.

---

## Archivos resultantes

| Archivo | Estado |
|---|---|
| `interactive/index.html` | Interfaz con interruptores, mapas antes/después, registro en vivo y resultados |
| `interactive/server.py` | Servidor local que ejecuta el agente Claude y transmite los pasos |
| `interactive/README.md` | Instrucciones de ejecución |
| `interactive/data.js`, `interactive/build_data.py` | Creados en la primera versión y eliminados en la segunda |

## Limitaciones conocidas
- El servidor y la página completa no se ejecutaron de punta a punta en un navegador; solo se verificó la sintaxis del JavaScript y una corrida del agente en proceso.
- Cada simulación llama a la API de Anthropic y tiene un costo pequeño.
