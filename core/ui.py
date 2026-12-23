"""Small pieces of interface shared by the tools."""

import streamlit as st

from core.gemini import GeminiError, generate


def ask(message: str, prompt: str, system: str, schema=None) -> str | None:
    """Call Gemini with a loading message. Shows any error and returns None."""
    try:
        with st.spinner(message):
            return generate(prompt, system, schema)
    except GeminiError as error:
        st.error(str(error))
        return None


def bullets(items: list[str]) -> str:
    return "\n".join(f"- {item}" for item in items)
