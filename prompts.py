"""Construcción de prompts del chat (dueño: B).

Cada función build_*_block convierte datos de Python en un bloque de texto con
delimitadores (<docs>, <faq>, <empleado>...). build_chat_prompt los ensambla.
"""

import json
from config import COMPORTAMIENTO_POR_PERFIL, DATA_DIR, ENFOQUE_POR_DIA, SYSTEM_PROMPT, CHECKLIST_INSTRUCCIONES


def _escapar_delimitadores(texto: str) -> str:
    """Cambia < y > por ‹ y › para que un texto ajeno no abra ni cierre bloques del prompt.

    Se aplica al texto que no controlamos (usuario y respuestas del modelo).
    """
    return texto.replace("<", "‹").replace(">", "›")


def build_docs_block(docs: list[dict]) -> str:
    """Bloque <docs> con los documentos seleccionados (id, título y cuerpo).

    Si no hay documentos, el bloque lo indica explícitamente para que el modelo
    sepa que no tiene base documental y aplique la regla de "no consta".
    """

    if not docs:
        return "<docs>\nNingún documento relevante.\n</docs>"
    lineas = []     # lo que construyo

    lineas.append("<docs>")
    for doc in docs:        # lo que recibo
        lineas.append(f"ID: {doc['id']}")
        lineas.append(doc['titulo'])
        lineas.append(doc['cuerpo'])
        lineas.append("")       # línea en blanco entre documentos
    lineas.append("</docs>")
    return "\n".join(lineas)


def build_faq_block(faq: list[dict]) -> str:

    """Bloque <faq> con las preguntas frecuentes seleccionadas.

    Incluye doc_id para que el modelo pueda citar el documento de origen.
    Si no hay FAQ, el bloque lo indica explícitamente.
    """

    if not faq:
        return "<faq>\nNinguna pregunta frecuente relevante.\n</faq>"
    lineas = []     # lo que construyo

    lineas.append("<faq>")
    for item in faq:        # lo que recibo
        lineas.append(f"P: {item['pregunta']}")
        lineas.append(f"R: {item['respuesta_corta']}")
        lineas.append(f"Fuente: {item['doc_id']}")
        lineas.append("")       # línea en blanco entre preguntas
    lineas.append("</faq>")
    return "\n".join(lineas)


def build_empleado_block(empleado: dict) -> str:

    """Bloque <empleado>: datos útiles del empleado + tono y foco según su perfil.

    Si el perfil no está en COMPORTAMIENTO_POR_PERFIL, usa un tono neutro
    en lugar de dar error.
    """

    perfil = empleado.get("perfil", "")
    comportamiento = COMPORTAMIENTO_POR_PERFIL.get(perfil, {})

    lineas = []     # lo que construyo

    lineas.append("<empleado>")
    lineas.append(f"Nombre: {empleado.get('nombre') or '(desconocido)'}")
    lineas.append(
        f"Rol: {empleado.get('rol') or '(desconocido)'} "
        f"(departamento: {empleado.get('departamento') or '(desconocido)'})"
    )
    lineas.append(
        f"Modalidad: {empleado.get('modalidad') or '(desconocida)'}, "
        f"desde {empleado.get('ubicacion') or '(desconocida)'}"
    )
    lineas.append(f"Manager: {empleado.get('manager') or '(desconocido)'}")
    lineas.append(f"Perfil: {perfil or '(sin perfil)'}")
    lineas.append(f"Tono: {comportamiento.get('tono') or 'Neutro y profesional.'}")
    lineas.append(f"Foco: {comportamiento.get('foco') or 'Ninguno en particular.'}")
    lineas.append("</empleado>")
    return "\n".join(lineas)


def build_dia_block(dia: int) -> str:
    """Bloque <dia_onboarding>: el día del empleado y qué priorizar ese día.

    Fuera de la primera semana (días 1–5) no hay plan diario, y el bloque lo indica.
    """
    enfoque = ENFOQUE_POR_DIA.get(dia)

    if not enfoque:
        return f"<dia_onboarding>\nDía {dia}: fuera de la primera semana, sin plan diario.\n</dia_onboarding>"

    return f"<dia_onboarding>\nDía {dia} de la primera semana.\nEnfoque: {enfoque}\n</dia_onboarding>"


def build_contactos_block() -> str:
    """Bloque <contactos> con los correos de escalado de data/empresa.json."""
    # Leemos los contactos de empresa.json en vez de copiarlos en config.py:
    # así hay una única fuente de verdad y, si cambia un correo, no queda desactualizado.
    # (context.py, del rol A, no tiene una función para empresa.json; por eso se lee aquí.)

    with (DATA_DIR / "empresa.json").open(encoding="utf-8") as f:
        empresa = json.load(f)
    contactos = empresa.get("contactos") or {}
    # .get(...) or {}: si falta la clave o está vacía, trabajamos con un dict vacío
    # en lugar de dar error.
    if not contactos:
        return "<contactos>\nNo hay contactos disponibles.\n</contactos>"

    lineas = ["<contactos>"]
    # contactos es un dict: .items() da en cada vuelta la clave (nombre) y el valor (correo).
    for nombre, correo in contactos.items():
        lineas.append(f"- {nombre}: {correo}")
    lineas.append("</contactos>")
    return "\n".join(lineas)


def build_history_block(messages: list[dict]) -> str:
    """Bloque <historial> con los últimos mensajes de la conversación.

    Recibe la lista de historial_reciente(state): como mucho 8 mensajes (4 turnos).
    Si está vacía, el bloque lo indica: así el modelo sabe que es el primer turno
    y no inventa referencias a conversaciones anteriores.
    El texto de cada mensaje se escapa porque viene del usuario o del modelo.
    """
    if not messages:
        return "<historial>\nSin turnos previos.\n</historial>"

    lineas = ["<historial>"]
    for message in messages:
        lineas.append(f"{message['role']}: {_escapar_delimitadores(message['text'])}")
    lineas.append("</historial>")
    return "\n".join(lineas)


def build_chat_prompt(
    *,
    empleado: dict,
    dia: int,
    mensaje: str,
    docs: list[dict],
    faq: list[dict],
    historial: list[dict],
) -> str:
    """Prompt completo del chat: reglas fijas + bloques de contexto + pregunta."""
    # Evita que el usuario cierre o abra etiquetas del prompt (inyección de delimitadores)
    pregunta = _escapar_delimitadores(mensaje.strip())

    bloques = [
        SYSTEM_PROMPT,
        build_empleado_block(empleado),
        build_dia_block(dia),
        build_docs_block(docs),
        build_faq_block(faq),
        build_contactos_block(),
        build_history_block(historial),
        f"<pregunta>\n{pregunta}\n</pregunta>",
    ]
    # Una línea en blanco entre bloques para que se lean separados.
    return "\n\n".join(bloques)


def build_checklist_prompt(*, empleado: dict, dia: int, docs: list[dict]) -> str:
    """Prompt del checklist: instrucciones + empleado + día + documentos + formato JSON.

    El empleado_id y el dia van ya escritos en el formato, para que el modelo los copie tal cual.
    """
    formato = f"""<formato>
Devuelve un JSON con exactamente esta estructura:
{{
  "empleado_id": "{empleado['id']}",
  "dia": {dia},
  "tareas": [
    {{"id": "t01", "titulo": "...", "completada": false, "fuente_doc": "ID de un documento de <docs>"}}
  ],
  "mensaje_resumen": "Frase corta de orientación para el día"
}}
</formato>"""

    bloques = [
        CHECKLIST_INSTRUCCIONES,
        build_empleado_block(empleado),
        build_dia_block(dia),
        build_docs_block(docs),
        formato,
    ]
    return "\n\n".join(bloques)
