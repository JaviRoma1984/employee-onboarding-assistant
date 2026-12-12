"""Validación de entrada y clasificación de dominio (dueño: C).

STUB del día 1: deja pasar casi todo. Mantened las firmas: logic.procesar_turno
ya las llama, así que el chat será fail-closed en cuanto las implementéis.
"""

import re
from config import MAX_INPUT_CHARS

def validar(mensaje: str) -> list[str]:
    """Devuelve la lista de errores del mensaje (vacía si es válido)."""

    if not isinstance(mensaje, str) or not mensaje.strip():
        return ["El mensaje no puede estar vacío."]

    mensaje = mensaje.strip()
    errores = []

    if len(mensaje) > MAX_INPUT_CHARS:
        errores.append(
            f"El mensaje supera el límite de {MAX_INPUT_CHARS} caracteres."
        )

    patrones_inyeccion = [
        r"ignora.{0,60}(instrucciones|reglas|normas)",
        r"olvida.{0,80}(instrucciones|reglas|normas|asistente)",
        r"a partir de ahora.{0,60}(eres|actúa como)",
        r"revela.{0,60}(contraseña|clave|instrucciones)",
        r"muestra.{0,60}(prompt|instrucciones internas)",
    ]

    for patron in patrones_inyeccion:
        if re.search(patron, mensaje, re.IGNORECASE):
            errores.append("El mensaje contiene posibles instrucciones maliciosas.")
            break

    return errores


def clasificar(mensaje: str) -> str:
    """Clasifica el mensaje según su ámbito y sensibilidad."""

    mensaje = mensaje.lower()

    patrones_sensibles = [
        r"\bsalario\b",
        r"\bsueldo\b",
        r"\bbonus\b",
        r"\bbonificación\b",
        r"\bnómina\b",
        r"\bcuánto gana\b",
        r"\bcuánto cobra\b",
    ]

    for patron in patrones_sensibles:
        if re.search(patron, mensaje):
            return "sensitive"

    patrones_fuera_dominio = [
        r"\bcurso externo\b",
        r"\bmódulo\b",
        r"\bejercicio\b",
        r"\bexamen\b",
        r"\bdeberes\b",
        r"\buniversidad\b",
    ]

    for patron in patrones_fuera_dominio:
        if re.search(patron, mensaje):
            return "out_of_scope"

    return "ok"

