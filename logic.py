"""Orquestación: turno de chat y checklist (dueño: B).

- procesar_turno: chat fail-closed (validar → clasificar → contexto → historial
  → prompt → llamar_llm → guardar turno).
- generar_checklist: checklist JSON del día (1–5) validado con las 7 reglas (fail-closed).
Mantened las firmas de procesar_turno y generar_checklist (contrato del equipo).
"""

import json

from config import ENFOQUE_POR_DIA, MENSAJES_RECHAZO
from context import cargar_docs, seleccionar_contexto
from gemini_client import llamar_llm
from prompts import build_chat_prompt, build_checklist_prompt
from state import agregar_turno, historial_reciente
from validators import clasificar, validar

# Campos obligatorios del checklist (formato de la Funcionalidad 2 del enunciado).
CAMPOS_CHECKLIST = {"empleado_id", "dia", "tareas", "mensaje_resumen"}
CAMPOS_TAREA = {"id", "titulo", "completada", "fuente_doc"}
# Consulta para elegir los documentos del checklist. Funciona con la selección actual
# de context.py y con la versión por días de Javier (feature/contexto-dia).
CONSULTA_CHECKLIST = "Plan del día de onboarding: tareas"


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
        dia=dia,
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


def validar_checklist(
    texto: str,
    *,
    empleado_id: str,
    dia: int,
    ids_enviados: set[str],
) -> tuple[dict | None, list[str]]:
    """Comprueba las 7 reglas del checklist (Parte 3, punto 7, del enunciado).

    Devuelve (checklist, []) si es válido, o (None, errores) con todos los motivos.
    """
    # Regla 1: JSON válido y con forma de objeto.
    try:
        checklist = json.loads(texto)
    except json.JSONDecodeError:
        return None, ["La respuesta del modelo no es un JSON válido."]
    if not isinstance(checklist, dict):
        return None, ["El JSON del modelo no es un objeto con claves."]

    # Regla 2: campos obligatorios (bloqueante: sin ellos no se puede seguir).
    faltan = CAMPOS_CHECKLIST - checklist.keys()
    if faltan:
        return None, [f"Faltan campos en el checklist: {sorted(faltan)}"]

    tareas = checklist["tareas"]
    if not isinstance(tareas, list) or not tareas:
        return None, ["'tareas' debe ser una lista con al menos una tarea."]

    errores = []
    for i, tarea in enumerate(tareas, start=1):
        if not isinstance(tarea, dict):
            errores.append(f"La tarea {i} no es un objeto.")
            continue
        faltan = CAMPOS_TAREA - tarea.keys()
        if faltan:
            errores.append(f"A la tarea {i} le faltan campos: {sorted(faltan)}")
    if errores:
        return None, errores

    # Reglas 3 y 4: es el empleado y el día pedidos.
    if checklist["empleado_id"] != empleado_id:
        errores.append(f"empleado_id es {checklist['empleado_id']!r}, pero se pidió {empleado_id!r}.")
    if checklist["dia"] != dia:
        errores.append(f"dia es {checklist['dia']!r}, pero se pidió {dia!r}.")

    # Reglas 5, 6 y 7: cada tarea cita un documento real y enviado, y no está completada.
    ids_existentes = {doc["id"] for doc in cargar_docs()}
    for tarea in tareas:
        tid = tarea["id"]
        fuente = tarea["fuente_doc"]
        if not isinstance(fuente, str):
            errores.append(f"La tarea {tid}: fuente_doc debe ser un texto, no {type(fuente).__name__}.")
        elif fuente not in ids_existentes:
            errores.append(f"La tarea {tid} cita {fuente!r}, que no existe en onboarding_docs.json.")
        elif fuente not in ids_enviados:
            errores.append(f"La tarea {tid} cita {fuente!r}, que no se envió al modelo.")
        if tarea["completada"] is not False:
            errores.append(f"La tarea {tid} debe tener completada = false.")

    if errores:
        return None, errores
    return checklist, []


def generar_checklist(empleado: dict, dia: int) -> dict:
    """Genera el checklist JSON del día de onboarding (1–5), validado antes de devolverlo.

    Si el modelo falla o el JSON no cumple las 7 reglas, devuelve un error con los motivos:
    nunca un checklist a medias.
    """
    # 0. Día válido (1–5): si no, error sin llamar al modelo.
    if dia not in ENFOQUE_POR_DIA:
        return respuesta_error(
            "Día de onboarding no válido",
            [f"El checklist es para los días 1 a 5; se pidió el día {dia!r}."],
        )

        # 1. Documentos del día para este empleado.
    docs, _ = seleccionar_contexto(CONSULTA_CHECKLIST, empleado, dia)
    if not docs:
        return respuesta_error("Sin documentación para el checklist", ["No hay documentos para este empleado y día."])

    # 2. Prompt del checklist.
    prompt = build_checklist_prompt(empleado=empleado, dia=dia, docs=docs)

    # 3. Llamar a Gemini en modo JSON. Si falla, error.
    try:
        texto, metricas = llamar_llm(prompt, json_mode=True)
    except Exception as e:
        return respuesta_error("Error al llamar al modelo", [str(e)])

    # 4 y 5. Convertir y validar (las 7 reglas).
    ids_enviados = {doc["id"] for doc in docs}
    checklist, errores = validar_checklist(
        texto,
        empleado_id=empleado['id'],
        dia=dia,
        ids_enviados=ids_enviados,
    )
    if errores:
        return respuesta_error("Checklist no válido", errores)

    # 6. Todo correcto.
    return respuesta_ok(
        "Checklist generado",
        {"checklist": checklist, "docs_usados": sorted(ids_enviados), "metricas": metricas},
    )
