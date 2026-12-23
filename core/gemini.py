"""The only place in the app that talks to Gemini."""

import logging
import os
from pathlib import Path

import httpx2 as httpx
from dotenv import load_dotenv
from google import genai
from google.genai import errors, types

ENV_FILE = Path(__file__).resolve().parents[1] / ".env"
DEFAULT_MODEL = "gemini-3.5-flash-lite"
PLACEHOLDER = "paste_your_key_here"
logger = logging.getLogger(__name__)


class GeminiError(Exception):
    """A problem described in words the student can act on."""


def generate(prompt: str, system: str | None = None, schema=None) -> str:
    """Send a prompt to Gemini. With a schema, the reply is JSON text."""
    load_dotenv(ENV_FILE, override=True, encoding="utf-8-sig")
    key = os.getenv("GEMINI_API_KEY", "").strip()
    model = os.getenv("GEMINI_MODEL", "").strip() or DEFAULT_MODEL

    if not key or key == PLACEHOLDER:
        raise GeminiError(
            "No API key loaded. Add it to the .env file, save and try again."
        )

    options = types.HttpOptions(
        timeout=60_000,  # milliseconds
        retry_options=types.HttpRetryOptions(
            attempts=3,
            initial_delay=2,
            max_delay=10,
            http_status_codes=[500, 502, 503, 504],
        ),
    )
    settings = {"system_instruction": system, "max_output_tokens": 8192}
    if schema:
        settings["response_mime_type"] = "application/json"
        settings["response_schema"] = schema

    try:
        client = genai.Client(api_key=key, http_options=options)
        response = client.models.generate_content(
            model=model,
            contents=prompt,
            config=types.GenerateContentConfig(**settings),
        )
    except errors.APIError as error:
        logger.error("Gemini API error %s with model %s", error.code, model)
        raise GeminiError(_explain(error, model)) from error
    except httpx.TimeoutException as error:
        raise GeminiError("Gemini did not reply in time. Try again.") from error
    except httpx.TransportError as error:
        raise GeminiError(
            "Could not connect to Gemini. Check your internet, VPN or firewall."
        ) from error
    except Exception as error:
        logger.error("Unexpected error: %s", type(error).__name__)
        details = str(error).replace(key, "[key hidden]")
        raise GeminiError(
            f"Unexpected error: {type(error).__name__}: {details}"
        ) from error

    if not response.text or not response.text.strip():
        raise GeminiError("Gemini returned no text. Try rewording your input.")
    return response.text.strip()


def _explain(error: errors.APIError, model: str) -> str:
    code = error.code
    message = str(error.message)

    if code == 401 or "API key" in message:
        advice = "The API key was rejected. Check it in your .env file."
    elif code == 403:
        advice = "Your Google project does not have permission for this request."
    elif code == 400:
        advice = "Gemini refused the request as invalid."
    elif code == 404:
        advice = f"The model '{model}' was not found. Change GEMINI_MODEL in .env."
    elif code == 429:
        advice = "You have reached a usage limit. The details say which one."
    elif code == 503:
        advice = f"The model '{model}' is overloaded or unavailable."
    elif code == 504:
        advice = "Gemini took too long to process the request."
    elif code >= 500:
        advice = "Gemini had an internal server error."
    else:
        advice = "Gemini could not process the request."

    return f"{advice}\n\nDetails: {code} {error.status}: {message}"
