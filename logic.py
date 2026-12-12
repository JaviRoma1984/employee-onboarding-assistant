"""Orquestación: turno de chat y checklist (dueño: B).

- procesar_turno: chat fail-closed (validar → clasificar → contexto → historial
  → prompt → llamar_llm → guardar turno).
- generar_checklist: STUB hasta el D4 (checklist fijo con el formato del enunciado).
Mantened las firmas de procesar_turno y generar_checklist (contrato del equipo).
"""

from config import MENSAJES_RECHAZO
from context import seleccionar_contexto
from gemini_client import llamar_llm
from prompts import build_chat_prompt
from state import agregar_turno, historial_reciente
from validators import clasificar, validar


def respuesta_ok(mensaje: str, data: dict | None = None) -> dict:
    return {"status": "ok", "mensaje": mensaje, "data": data or {}}


def respuesta_error(mensaje: str, errores: list[str]) -> dict:
    return {"status": "error", "mensaje": mensaje, "data": {"errores": errores}}


def procesar_turno(state: dict, mensaje: str) -> dict:
    """Procesa un turno de chat. Fail-closed: valida y clasifica antes de llamar al modelo.

    Construye el prompt con <empleado>, <docs>, <faq>, <contactos>, <historial> y <pregunta>,
    con el tono según el perfil y el historial acotado a 4 turnos.
    """
    errores = validar(mensaje)
    if errores:
        return respuesta_error("Input rechazado", errores)

    categoria = clasificar(mensaje)
    if categoria != "ok":
        return respuesta_ok(
            "Rechazado sin llamar al modelo",
            {
                "respuesta": MENSAJES_RECHAZO.get(categoria, "No puedo ayudarte con esta consulta."),
                "docs_usados": [],
                "metricas": None,
            },
        )

    empleado = state.get("empleado", {})
    dia = state.get("dia_onboarding", 1)
    docs, faq = seleccionar_contexto(mensaje, empleado, dia)

    # Historial ANTES de guardar el turno actual (si no, la pregunta saldría dos veces).
    historial = historial_reciente(state)

    # El dossier completo.
    prompt = build_chat_prompt(
        empleado=empleado,
        mensaje=mensaje,
        docs=docs,
        faq=faq,
        historial=historial,
    )

    # Llamar a Gemini. Si falla, error SIN tocar el historial.
    try:
        texto, metricas = llamar_llm(prompt)    # intenta llamar a Gemini
    except Exception as e:      # si algo falla (sin cuota, clave errónea)
        return respuesta_error("Error al llamar al modelo", [str(e)])   # sale de la función con un error ordenado

    # Solo si ha ido bien: guardar pregunta y respuesta.
    agregar_turno(state, mensaje, texto)

    # Devolver.
    return respuesta_ok(
        "Turno completado",
        {"respuesta": texto, "docs_usados": [d["id"] for d in docs], "metricas": metricas},
    )


def generar_checklist(empleado: dict, dia: int) -> dict:
    """Genera el checklist JSON del día de onboarding (1–5).

    TODO (B, D4): pedir el JSON al modelo (json_mode=True), parsearlo y validarlo.
    STUB: checklist fijo con el formato del enunciado.
    """
    checklist = {
        "empleado_id": empleado.get("id"),
        "dia": dia,
        "tareas": [
            {
                "id": "t01",
                "titulo": "[stub] Unirse a los canales obligatorios de Slack",
                "completada": False,
                "fuente_doc": "doc_it_02",
            }
        ],
        "mensaje_resumen": "[stub] Checklist de prueba",
    }
    return respuesta_ok(
        "Checklist generado (stub)",
        {"checklist": checklist, "docs_usados": ["doc_it_02"], "metricas": None},
    )
