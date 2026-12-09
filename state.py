"""Estado de la sesión: empleado, día de onboarding e historial (Propietario: A).

Aquí guardo lo que el asistente tiene que recordar mientras dura una conversación.
El estado es un diccionario normal:

    {"empleado": {...}, "dia_onboarding": 1, "messages": [{"role": ..., "text": ...}]}

Guardo la conversación completa, pero al modelo solo le paso los últimos
MAX_HISTORY mensajes (4 turnos), para que el prompt no crezca sin límite.
"""

from config import MAX_HISTORY

# Los dos únicos autores posibles de un mensaje.
ROLES_VALIDOS = ("user", "assistant")


def inicializar_estado(empleado: dict, dia_onboarding: int = 1) -> dict:
    """Creo el estado de una conversación nueva, con el historial vacío."""
    return {
        "empleado": empleado,
        "dia_onboarding": dia_onboarding,
        "messages": [],
    }


def agregar_mensaje(state: dict, role: str, text: str) -> None:
    """Añado un mensaje al historial. `role` es "user" o "assistant"."""
    # Prefiero que falle enseguida: una errata como "asistant" ensuciaría
    # el historial sin que nadie se diera cuenta.
    if role not in ROLES_VALIDOS:
        raise ValueError(f"Rol no válido: {role!r}")
    state["messages"].append({"role": role, "text": text})


def agregar_turno(state: dict, pregunta: str, respuesta: str) -> None:
    """Añado un turno completo: la pregunta del empleado y la respuesta del asistente."""
    agregar_mensaje(state, "user", pregunta)
    agregar_mensaje(state, "assistant", respuesta)


def historial_reciente(state: dict, maximo: int = MAX_HISTORY) -> list[dict]:
    """Devuelvo los últimos `maximo` mensajes, del más antiguo al más nuevo."""
    # Ojo: lista[-0:] devuelve la lista ENTERA, por eso trato el 0 aparte.
    if maximo <= 0:
        return []
    # Al cortar la lista obtengo una copia: quien la use puede recortarla
    # o añadirle cosas sin alterar el historial guardado.
    return state["messages"][-maximo:]