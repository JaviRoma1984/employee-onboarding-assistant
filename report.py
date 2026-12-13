"""CSV e informe del benchmark en output/ (dueño: B).

Basado en el report.py del mini-benchmark del Sprint 7, adaptado a filas como dict.
"""

import csv
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from statistics import mean

from config import MODELS, OUTPUT_DIR, TEMPERATURE


def _stamp() -> str:
    return datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")


def guardar_csv(filas: list[dict]) -> Path:
    OUTPUT_DIR.mkdir(exist_ok=True)
    path = OUTPUT_DIR / f"benchmark_{_stamp()}.csv"
    if not filas:
        path.write_text("", encoding="utf-8")
        return path

    with path.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=list(filas[0].keys()))
        writer.writeheader()
        for fila in filas:
            writer.writerow(fila)
    return path


def _medias_por_modelo(filas: list[dict]) -> dict[str, dict[str, float]]:
    ok = [f for f in filas if not f["error"]]
    lat: dict[str, list[int]] = defaultdict(list)
    out_tok: dict[str, list[int]] = defaultdict(list)
    tot_tok: dict[str, list[int]] = defaultdict(list)                 

    for f in ok:
        lat[f["modelo"]].append(f["elapsed_ms"])
        if f["output_tokens"] is not None:
            out_tok[f["modelo"]].append(f["output_tokens"])
        if f["total_tokens"] is not None:                             
            tot_tok[f["modelo"]].append(f["total_tokens"])
    resumen: dict[str, dict[str, float]] = {}
    for modelo in MODELS:
        resumen[modelo] = {
            "runs_ok": float(len(lat.get(modelo, []))),
            "elapsed_ms_media": mean(lat[modelo]) if lat.get(modelo) else 0.0,
            "output_tokens_media": mean(out_tok[modelo]) if out_tok.get(modelo) else 0.0,
            "total_tokens_media": mean(tot_tok[modelo]) if tot_tok.get(modelo) else 0.0,
        }
    return resumen


def generar_reporte_md(filas: list[dict], csv_path: Path) -> Path:
    OUTPUT_DIR.mkdir(exist_ok=True)
    path = OUTPUT_DIR / f"report_{_stamp()}.md"
    medias = _medias_por_modelo(filas)
    errores = [f for f in filas if f["error"]]

    lineas = [
        "# Informe de benchmark — Employee Onboarding Assistant",
        "",
        f"- Generado: {datetime.now(timezone.utc).isoformat()}",
        f"- Temperatura: {TEMPERATURE}",
        f"- Modelos: {', '.join(MODELS)}",
        f"- CSV: `{csv_path.name}`",
        "",
        "## Latencia y tokens medios por modelo",
        "",
        "| Modelo | Runs OK | ms media | out tokens media | total tokens media |",
        "|--------|---------|----------|------------------|--------------------|",
    ]

    for modelo in MODELS:
        m = medias[modelo]
        lineas.append(
            f"| {modelo} | {int(m['runs_ok'])} | {m['elapsed_ms_media']:.0f} | "
            f"{m['output_tokens_media']:.1f} | {m['total_tokens_media']:.1f} |"
        )

    lineas.extend(["", "## Errores", ""])
    if errores:
        for e in errores:
            lineas.append(f"- `{e['pregunta_id']}` × `{e['modelo']}`: {e['error']}")
    else:
        lineas.append("Ninguno.")

    lineas.extend(
        [
            "",
            "## Siguiente paso",
            "",
            "Evaluad cada respuesta con `entregables/rubrica_benchmark.md` (escala 1–3).",
            "Completad `entregables/matriz_decision.md` y `entregables/recomendacion.md`.",
            "",
        ]
    )

    path.write_text("\n".join(lineas), encoding="utf-8")
    return path