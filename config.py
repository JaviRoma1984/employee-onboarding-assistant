"""Constantes del asistente (dueño: B). Los cambios se piden por PR a B.
Qué hace este módulo:
  - Define modelo Gemini, perfiles del asistente (`PERFILES`) y `ASSISTANT_CONFIG_DEFAULT`.
  - Guarda constantes de la Fase 2: dominio Python, patrones sospechosos, límites.

Para qué sirve:
  - Un solo sitio para cambiar parámetros sin tocar la lógica de cada función.
"""

from pathlib import Path

MODEL = "gemini-3.6-flash"
MODELS = [
    "gemini-3.6-flash",
    "gemini-3.5-flash-lite",
]

TEMPERATURE = 0.2
MAX_INPUT_CHARS = 2_000
MAX_DOCS = 3
MAX_FAQ = 2
MAX_HISTORY = 8  # 4 turnos = 4 pares usuario/asistente = 8 mensajes

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "output"

COMPORTAMIENTO_POR_PERFIL = {
    "dev_junior": {
        "tono": "Didáctico y cercano: explica con calma y define los términos que use.",
        "foco": "Primeros pasos, accesos y herramientas de ingeniería, y a quién preguntar.",
    },
    "comercial": {
        "tono": "Poco técnico y práctico: ve al grano y evita la jerga técnica.",
        "foco": "Herramientas comerciales y de su día a día, como el CRM.",
    },
    "remoto_eu": {
        "tono": "Profesional, claro y concreto. Respuestas completas para que pueda actuar de forma autónoma, sin referencias presenciales.",
        "foco": "Herramientas y políticas de trabajo remoto y desde otro país.",
    },
}
