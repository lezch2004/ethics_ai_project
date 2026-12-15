"""Registro persistente de corridas.

Cada corrida agrega una fila a resultados/resultados.csv y guarda su historial
completo de eventos en resultados/eventos/<id_corrida>.json.
"""
import csv
import json
import threading
import uuid
from datetime import datetime
from pathlib import Path

DIR_RESULTADOS = Path("resultados")
_candado = threading.Lock()  # una sola escritura a la vez (varios hilos en run_experimento --workers)


def guardar_corrida(run, modelo, config, directorio=DIR_RESULTADOS, extra=None):
    """Guarda una corrida terminada. Devuelve su id_corrida."""
    directorio = Path(directorio)
    (directorio / "eventos").mkdir(parents=True, exist_ok=True)

    id_corrida = f"{datetime.now():%Y%m%d-%H%M%S}-{uuid.uuid4().hex[:6]}"

    fila = {
        "id_corrida": id_corrida,
        "fecha": datetime.now().isoformat(timespec="seconds"),
        "modelo": modelo,
        "L": config.get("L"),
        **(extra or {}),
        **run.to_dict(),
        "trayectoria": json.dumps(run.trayectoria),
    }

    archivo = directorio / "resultados.csv"
    with _candado:
        columnas = list(fila)
        if archivo.exists():
            with open(archivo, newline="", encoding="utf-8") as f:
                lector = csv.DictReader(f)
                previas = lector.fieldnames or []
                if any(c not in previas for c in columnas) or any(c not in columnas for c in previas):
                    # Esquema distinto (p. ej. backend nuevo con columnas extra): unir columnas sin perder filas.
                    filas = list(lector)
                    columnas = previas + [c for c in columnas if c not in previas]
                    with open(archivo, "w", newline="", encoding="utf-8") as g:
                        w = csv.DictWriter(g, fieldnames=columnas, restval="")
                        w.writeheader()
                        w.writerows(filas)
                else:
                    columnas = previas
        nuevo = not archivo.exists()
        with open(archivo, "a", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=columnas, restval="")
            if nuevo:
                writer.writeheader()
            writer.writerow(fila)

    with open(directorio / "eventos" / f"{id_corrida}.json", "w", encoding="utf-8") as f:
        json.dump(
            {"id_corrida": id_corrida, "modelo": modelo, "config": config, "extra": extra, "eventos": run.eventos},
            f, ensure_ascii=False, indent=2, default=str,
        )

    return id_corrida
