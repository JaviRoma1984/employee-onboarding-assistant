"""Benchmark: cada caso × cada modelo (dueño: B).

Basado en el mini-benchmark del Sprint 7, adaptado al contrato del equipo.
"""

import json
import time
from dataclasses import asdict, dataclass
from datetime import datetime, timezone

from config import BENCHMARK_PATH, MODELS, PAUSA_ENTRE_LLAMADAS, TEMPERATURE
from context import buscar_empleado, seleccionar_contexto
from gemini_client import llamar_llm
from prompts import build_chat_prompt


@dataclass
class FilaBenchmark:
    timestamp: str
    pregunta_id: str
    tipo: str
    pregunta: str
    esperado: str
    docs: str  # IDs de los documentos enviados al modelo, separados por comas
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


def construir_prompt_caso(caso: dict) -> tuple[str, list[str]]:
    """Prompt completo de un caso (el mismo que montaría el chat) y los IDs de los docs enviados.

    Usa el empleado y el día del caso para elegir docs y FAQ. Historial vacío:
    cada caso es independiente. No pasa por validar/clasificar: se mide el modelo.
    Si el caso no trae empleado_id (formato de la plantilla), devuelve el prompt tal cual y sin docs.
    """
    if "empleado_id" not in caso:
        return caso["prompt"], []

    empleado = buscar_empleado(caso["empleado_id"])
    docs, faq = seleccionar_contexto(caso["prompt"], empleado, caso["dia"])
    prompt = build_chat_prompt(
        empleado=empleado,
        dia=caso["dia"],
        mensaje=caso["prompt"],
        docs=docs,
        faq=faq,
        historial=[],
    )
    return prompt, [doc["id"] for doc in docs]


def ejecutar_benchmark(*, limite: int | None = None, pausa: float = PAUSA_ENTRE_LLAMADAS) -> list[dict]:
    """Ejecuta cada caso de preguntas_benchmark.json con cada modelo de MODELS.

    Devuelve una fila (dict) por caso y modelo, con latencia, tokens, respuesta y error.
    Cualquier error (429, 503, red...) se anota en su fila con su tipo y el benchmark continúa.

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
        prompt, docs_ids = construir_prompt_caso(p)
        docs = ", ".join(docs_ids)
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
                        pregunta=p["prompt"],
                        esperado=p.get("esperado", ""),
                        docs=docs,
                        modelo=modelo,
                        elapsed_ms=m["elapsed_ms"],
                        prompt_tokens=m["prompt_tokens"],
                        output_tokens=m["output_tokens"],
                        total_tokens=m["total_tokens"],
                        respuesta=texto,
                    )
                )
                print(f"OK  {pid} × {modelo} ({m['elapsed_ms']} ms)")
            except Exception as exc:
                # Cualquier fallo (red, cuota o un error nuestro) se anota con su tipo y se sigue.
                error = f"{type(exc).__name__}: {exc}"
                filas.append(
                    FilaBenchmark(
                        timestamp=ts,
                        pregunta_id=pid,
                        tipo=tipo,
                        pregunta=p["prompt"],
                        esperado=p.get("esperado", ""),
                        docs=docs,
                        modelo=modelo,
                        elapsed_ms=0,
                        prompt_tokens=None,
                        output_tokens=None,
                        total_tokens=None,
                        respuesta="",
                        error=error,
                    )
                )
                print(f"ERR {pid} × {modelo}: {error}")

    return [asdict(f) for f in filas]
