"""
Lee `GEMINI_API_KEY` desde `.env` (python-dotenv)
Si no hay clave, la pide por consola con `getpass`
"""

import os
import getpass

from dotenv import load_dotenv

_configured = False


def configurar_gemini_api_key() -> None:
    global _configured
    if _configured:
        return

    load_dotenv()

    if not os.getenv("GEMINI_API_KEY"):
        clave = getpass.getpass("Pega aquí tu GEMINI_API_KEY (input oculto): ").strip()
        if not clave:
            raise RuntimeError(
                "No se ha introducido GEMINI_API_KEY. Añádela al fichero .env (ver .env.example)."
            )
        os.environ["GEMINI_API_KEY"] = clave

    print("GEMINI_API_KEY configurada.")
    _configured = True
