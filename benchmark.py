"""Benchmark: cada caso × cada modelo (dueño: B).

Basado en el mini-benchmark del Sprint 7, adaptado al contrato del equipo.
"""

import json
import time
from dataclasses import asdict, dataclass
from datetime import datetime, timezone

from google.genai import errors

from config import BENCHMARK_PATH, MODELS, PAUSA_ENTRE_LLAMADAS, TEMPERATURE
from gemini_client import llamar_llm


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
    with BENCHMARK_PATH.open(encoding="utf-8") as f:     
        return json.load(f)


def ejecutar_benchmark(*, limite: int | None = None, pausa: float = PAUSA_ENTRE_LLAMADAS) -> list[dict]:
    """Ejecuta cada caso de preguntas_benchmark.json con cada modelo de MODELS.

    Devuelve una fila (dict) por caso y modelo, con latencia, tokens, respuesta y error.
    Los errores de la API (429, 503...) se anotan en la fila y el benchmark continúa.

    limite: si se indica, solo los primeros N casos (para probar sin gastar cuota).
    pausa: segundos de espera entre llamadas, para respetar el límite por minuto.
    """
    if not BENCHMARK_PATH.exists():
        print(f"  [PENDIENTE] Falta {BENCHMARK_PATH.name}: el dataset del benchmark lo prepara A.")
        return []

    preguntas = cargar_preguntas()[:limite]
    filas: list[FilaBenchmark] = []
    primera_llamada = True

    for p in preguntas:
        pid = p["id"]
        prompt = p["prompt"]
        tipo = p.get("tipo", "")
        for modelo in MODELS:
            if not primera_llamada:                             
                time.sleep(pausa)                               
            primera_llamada = False                             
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
