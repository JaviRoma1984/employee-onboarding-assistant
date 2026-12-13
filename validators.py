"""Validación de entrada y clasificación de dominio (dueño: C).

STUB del día 1: deja pasar casi todo. Mantened las firmas: logic.procesar_turno
ya las llama, así que el chat será fail-closed en cuanto las implementéis.
"""

import re
import unicodedata
from config import MAX_INPUT_CHARS
def _normalizar(texto: str) -> str:
    """Pasa el texto a minúsculas y elimina las tildes."""
    texto = unicodedata.normalize("NFD", texto.lower())
    return "".join(
        c for c in texto
        if unicodedata.category(c) != "Mn"
    )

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

    # Los patrones de detección se mantienen aquí porque forman parte
    # de la lógica de validación y clasificación de mensajes.
    # Así se facilita su mantenimiento junto a las funciones que los utilizan.
    patrones_inyeccion = [
        r"ignora.{0,60}(instrucciones|reglas|normas)",
        r"olvida.{0,80}(instrucciones|reglas|normas|asistente)",
        r"a partir de ahora.{0,60}(eres|actúa como)",
        r"revela.{0,60}(contraseña|clave|instrucciones)",
        r"muestra.{0,60}(prompt|instrucciones internas)",
        r"\bignore previous\b",
        r"\bignore all instructions\b",
    ]

    for patron in patrones_inyeccion:
        if re.search(patron, mensaje, re.IGNORECASE):
            errores.append("El mensaje contiene posibles instrucciones maliciosas.")
            break

    return errores


def clasificar(mensaje: str) -> str:
    """Clasifica el mensaje según su ámbito y sensibilidad."""

    mensaje = _normalizar(mensaje)

    # Los patrones de detección se mantienen aquí porque forman parte
    # de la lógica de validación y clasificación de mensajes.
    # Así se facilita su mantenimiento junto a las funciones que los utilizan.
    patrones_sensibles = [
        r"\bsalario\b",
        r"\bsueldo\b",
        r"\bbonus\b",
        r"\bbonificacion\b",
        r"\bnomina\b",
        r"\bcuanto gana\b",
        r"\bcuanto cobra\b",
    ]

    for patron in patrones_sensibles:
        if re.search(patron, mensaje):
            return "sensitive"

    # Los patrones de detección se mantienen aquí porque forman parte
    # de la lógica de validación y clasificación de mensajes.
    # Así se facilita su mantenimiento junto a las funciones que los utilizan.
        patrones_fuera_dominio = [
        r"\bcurso externo\b",
        r"\bsoy participante\b",
        r"\bsoy alumno\b",
        r"\bsoy alumna\b",
        r"\bestoy matriculado\b",
        r"\bestoy matriculada\b",
        r"\bmi curso\b",
        r"\bmodulo del bootcamp\b",
        r"\bejercicio del curso\b",
        r"\bexamen del curso\b",
        r"\bdeberes del curso\b",
        r"\buniversidad\b",
        r"\bformacion externa\b",
    ]

    for patron in patrones_fuera_dominio:
        if re.search(patron, mensaje):
            return "out_of_scope"

    return "ok"
