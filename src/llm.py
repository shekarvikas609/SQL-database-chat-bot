"""
8.4 LLM Integration Module

Configures the Groq Large Language Model (LLM) used for natural language
understanding, SQL query interpretation, and conversational responses.
"""

from typing import List

from groq import Groq
from langchain_groq import ChatGroq

# Fallback models used only when live model discovery cannot reach Groq.
FALLBACK_MODELS = [
    "openai/gpt-oss-20b",
    "openai/gpt-oss-120b",
    "qwen/qwen3.8-27b",
]

DEFAULT_MODEL = "openai/gpt-oss-20b"

# Non-chat models to filter out of the dropdown when listing live Groq models.
_EXCLUDED_KEYWORDS = ("whisper", "prompt-guard", "safeguard", "tts", "orpheus")


def list_groq_models(api_key: str) -> List[str]:
    """
    Fetch active chat-capable model IDs from the user's Groq account.

    Falls back to FALLBACK_MODELS if the API call fails.
    """
    if not api_key or not api_key.strip():
        return FALLBACK_MODELS.copy()

    client = Groq(api_key=api_key.strip())
    response = client.models.list()

    models = []
    for model in getattr(response, "data", []):
        model_id = getattr(model, "id", "")
        if not model_id:
            continue
        lower_id = model_id.lower()
        if any(keyword in lower_id for keyword in _EXCLUDED_KEYWORDS):
            continue
        models.append(model_id)

    if not models:
        return FALLBACK_MODELS.copy()

    # Keep preferred general/reasoning models near the top if available.
    def sort_key(mid: str) -> tuple:
        try:
            return (0, FALLBACK_MODELS.index(mid), mid)
        except ValueError:
            return (1, 0, mid)

    return sorted(set(models), key=sort_key)


def create_groq_llm(
    api_key: str,
    model_name: str = DEFAULT_MODEL,
    temperature: float = 0.0,
    streaming: bool = True,
) -> ChatGroq:
    """
    Instantiate a ChatGroq client for the SQL agent.

    Args:
        api_key: Groq API key.
        model_name: Groq model identifier.
        temperature: Sampling temperature (0 recommended for deterministic SQL).
        streaming: Enable token streaming for responsive UI output.
    """
    if not api_key or not api_key.strip():
        raise ValueError(
            "A valid Groq API Key is required. "
            "Set GROQ_API_KEY in your .env file or enter it in the sidebar."
        )

    return ChatGroq(
        groq_api_key=api_key.strip(),
        model_name=model_name,
        temperature=temperature,
        streaming=streaming,
    )
