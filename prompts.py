"""Construcción de prompts del chat (dueño: B).

Cada función build_*_block convierte datos de Python en un bloque de texto con
delimitadores (<docs>, <faq>, <empleado>...). build_chat_prompt los ensambla.
"""

from config import COMPORTAMIENTO_POR_PERFIL, SYSTEM_PROMPT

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