"""Benchmark: cada caso × cada modelo (dueño: B).

Basado en el mini-benchmark del Sprint 7, adaptado al contrato del equipo.
"""

import json
from dataclasses import dataclass, asdict
from datetime import datetime, timezone

from config import BENCHMARK_PATH, MODELS, TEMPERATURE    # ← PREGUNTAS_PATH → BENCHMARK_PATH
from gemini_client import llamar_llm                      # ← llamar_gemini → llamar_llm
from google.genai import errors

@dataclass
class FilaBenchmark:
    timestamp: str
    pregunta_id: str
    tipo: str
    modelo: str
    elapsed_ms: int
    prompt_tokens: int | None
    output_tokens: int | None
    total_tokens: int | None
    respuesta: str
    error: str | None = None


def cargar_preguntas() -> list[dict]:
    with BENCHMARK_PATH.open(encoding="utf-8") as f:      # ← PREGUNTAS_PATH → BENCHMARK_PATH
        return json.load(f)


def ejecutar_benchmark() -> list[dict]:
    preguntas = cargar_preguntas()
    filas: list[FilaBenchmark] = []

    for p in preguntas:
        pid = p["id"]
        prompt = p["prompt"]
        tipo = p.get("tipo", "")
        for modelo in MODELS:
            ts = datetime.now(timezone.utc).isoformat()
            try:
                texto, m = llamar_llm(prompt, model=modelo, temperature=TEMPERATURE)
                filas.append(
                    FilaBenchmark(
                        timestamp=ts,
                        pregunta_id=pid,
                        tipo=tipo,
                        modelo=modelo,
                        elapsed_ms=m["elapsed_ms"],
                        prompt_tokens=m["prompt_tokens"],
                        output_tokens=m["output_tokens"],
                        total_tokens=m["total_tokens"],
                        respuesta=texto,
                    )
                )
                print(f"OK  {pid} × {modelo} ({m['elapsed_ms']} ms)")
            except errors.APIError as exc:
                filas.append(
                    FilaBenchmark(
                        timestamp=ts,
                        pregunta_id=pid,
                        tipo=tipo,
                        modelo=modelo,
                        elapsed_ms=0,
                        prompt_tokens=None,
                        output_tokens=None,
                        total_tokens=None,
                        respuesta="",
                        error=str(exc),
                    )
                )
                print(f"ERR {pid} × {modelo}: {exc}")

    return [asdict(f) for f in filas]


def filas_a_dicts(filas: list[FilaBenchmark]) -> list[dict]:
    return [asdict(f) for f in filas]
