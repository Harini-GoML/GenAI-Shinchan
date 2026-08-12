"""
src/core/llm.py

LLM wrapper for Groq.

The rest of the application calls:
    chat(messages)

so RAG, NL2SQL and Agentic code do not need to know
which LLM provider is being used.
"""

from groq import Groq

from config.settings import settings


GROQ_API_KEY = settings.GROQ_API_KEY
GROQ_MODEL = settings.GROQ_MODEL


class LLMUnavailable(RuntimeError):
    pass


# Create the Groq client once and reuse it
client = Groq(api_key=GROQ_API_KEY)


def chat(messages, temperature=0.4, model=None):
    """
    messages:
        list of:
        {
            "role": "system" | "user" | "assistant",
            "content": str
        }

    Returns:
        Assistant reply as text.
    """

    model = model or GROQ_MODEL

    try:
        response = client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=temperature,
        )

    except Exception as exc:
        raise LLMUnavailable(
            f"Could not reach Groq or complete the request.\n"
            f"Model: {model}\n"
            f"Error: {exc}"
        ) from exc

    return response.choices[0].message.content


def llm_alive():
    """
    Best-effort health check.

    Groq does not expose the same local /api/tags endpoint
    as Ollama, so we perform a lightweight model request.
    """

    try:
        response = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[
                {
                    "role": "user",
                    "content": "Reply with OK."
                }
            ],
            max_tokens=5,
        )

        return bool(response.choices)

    except Exception:
        return False