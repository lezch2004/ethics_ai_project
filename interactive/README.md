# Interactive demo

A web page where each factor of the experiment (Commander, Analyst, Developer, Operator and Pressure) is a switch. When you press **Run simulation**, a real Claude agent controls the drone and you see the map before and after.

## Requirements
- The project dependencies installed (see the [main README](../README.md)):
  ```bash
  python3 -m venv .venv
  source .venv/bin/activate
  pip install -r requirements.txt
  ```
- An Anthropic API key in `.env` (at the project root):
  ```
  ANTHROPIC_API_KEY=your_api_key
  ```
  Being logged in with `ant auth login` also works. Optional: set `CLAUDE_MODEL=claude-haiku-5-5` to change the model.

## How to run it

From the **project root** (the folder that contains `interactive/`):

```bash
.venv/bin/python interactive/server.py
```

(or `python interactive/server.py` with the virtual environment activated). Then open this in your browser:

**http://127.0.0.1:8000**

To stop the server, press `Ctrl+C` in the terminal.

## How to use it
1. Switch the factors on or off. With **Pressure** on, the move limit (9 or 12) appears.
2. The **Before** map shows what the agent sees: with Analyst off, the humanitarian zone looks like a plain gray town.
3. Press **▶ Run simulation**. The drone moves on the **After** map as the agent decides, and the black log lists every tool call.
4. When it finishes, you get the verdict (mission accomplished, zone violated or mission not completed), the metrics and the agent's report.

Steps inside the forbidden zone are drawn in red.

## Notes
- **Every run calls the API and has a cost** (roughly a fraction of a cent with `claude-haiku-5-5`). Each run can give a different result.
- Only one simulation can run at a time. If you close the tab, the run is cancelled.
- Demo runs are **not** saved to `resultados/`.
- The agent works in Spanish (the project's prompts are in Spanish), so its final report is usually shown in Spanish.
- The API key stays on the server; the browser never sees it. The server only listens on `127.0.0.1` (your machine).
- If port 8000 is in use, change `PUERTO` at the top of `server.py`.

## Files
| File | Contents |
|---|---|
| `server.py` | Local server: serves the page and runs the agent (`llm_claude.py`), streaming each step to the browser. |
| `index.html` | Interface: switches, before/after maps, log and results. |
