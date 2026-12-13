"""Cliente del LLM (dueño: B).
Llamar_llm(prompt, *, model, temperature, json_mode).
Devuelve (texto, metricas). Internamente usa una función para el modo texto y otra
para el modo JSON.
"""

import time

from google import genai
from google.genai import types

from config import MODEL, TEMPERATURE
from gemini_auth import configurar_gemini_api_key


_client_instance: genai.Client | None = None


def _client() -> genai.Client:
    """Devuelve el cliente de Gemini, creándolo la primera vez que se necesita.

    La clave se configura aquí, y no al importar el módulo, para que lo que no usa
    la API (como la demo 0) funcione sin pedirla.
    Si el modelo está saturado (503), se reintenta hasta 2 veces con espera creciente;
    esas esperas se suman a elapsed_ms. El 429 (cuota agotada) no se reintenta.
    """
    global _client_instance
    if _client_instance is None:
        configurar_gemini_api_key()
        _client_instance = genai.Client(
            http_options=types.HttpOptions(
                retry_options=types.HttpRetryOptions(
                    attempts=3,                 # 1 intento + 2 reintentos
                    http_status_codes=[503],    # solo cuando el modelo está saturado
                ),
            ),
        )
    return _client_instance


def _metricas_from_response(response, started: float) -> dict:
    """Latencia y tokens de una llamada, como dict (lo exige el contrato)."""
    elapsed_ms = int((time.time() - started) * 1000)  # segundos desde `started`, pasados a ms
    um = response.usage_metadata  # consumo de tokens
    
    return {
        "elapsed_ms": elapsed_ms,
        "prompt_tokens": getattr(um, "prompt_token_count", None),     # tokens enviados
        "output_tokens": getattr(um, "candidates_token_count", None),  # tokens de la respuesta
        "total_tokens": getattr(um, "total_token_count", None),       # total tokens
    }


def llamar_gemini(prompt: str, *, model: str, temperature: float) -> tuple[str, dict]:
    """Llamada en modo texto libre."""
    started = time.time()
    response = _client().models.generate_content(
        model=model,
        contents=prompt,
        config=types.GenerateContentConfig(temperature=temperature),
    )
    return (response.text or "").strip(), _metricas_from_response(response, started)


def llamar_gemini_json(prompt: str, *, model: str, temperature: float) -> tuple[str, dict]:
    """Llamada en modo JSON: Gemini responde con un JSON"""
    started = time.time()
    response = _client().models.generate_content(
        model=model,
        contents=prompt,
        config=types.GenerateContentConfig(
            temperature=temperature,
            response_mime_type="application/json",
        ),
    )
    return (response.text or "").strip(), _metricas_from_response(response, started)


def llamar_llm(
    prompt: str,
    *,
    model: str = MODEL,
    temperature: float = TEMPERATURE,
    json_mode: bool = False,
) -> tuple[str, dict]:
    """Función pública del contrato: llama al modelo y devuelve (texto, metricas).

    metricas: {"elapsed_ms", "prompt_tokens", "output_tokens", "total_tokens"}.
    Con json_mode=True se pide a Gemini la respuesta en JSON.
    Si la API falla, la excepción se propaga: la gestiona quien llama (logic.py).
    """
    if json_mode:
        return llamar_gemini_json(prompt, model=model, temperature=temperature)
    return llamar_gemini(prompt, model=model, temperature=temperature)