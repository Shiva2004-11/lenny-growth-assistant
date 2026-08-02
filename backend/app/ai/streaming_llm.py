from groq import Groq

from app.core.config import settings


def _resolve_groq_model(model: str) -> str:
    """
    Map deprecated Groq models to supported models.
    """

    decommissioned = {
        "mixtral-8x7b-32768": "llama-3.1-8b-instant",
        "llama-3.3-70b-versatile": "llama-3.1-8b-instant",
    }

    return decommissioned.get(model, model)


client = Groq(
    api_key=settings.GROQ_API_KEY
)


def stream_llm(messages: list):
    """
    Stream the response from Groq token by token.

    Yields:
        str
    """

    model_name = _resolve_groq_model(settings.GROQ_MODEL)

    stream = client.chat.completions.create(
        model=model_name,
        messages=messages,
        temperature=0.3,
        stream=True,
    )

    for chunk in stream:

        if (
            chunk.choices
            and chunk.choices[0].delta.content
        ):

            yield chunk.choices[0].delta.content