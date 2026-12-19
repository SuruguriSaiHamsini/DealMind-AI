from groq import Groq

from backend.config import get_groq_config


class GroqServiceError(RuntimeError):
    pass


class GroqService:
    def __init__(self, model: str = "openai/gpt-oss-120b"):
        config = get_groq_config()
        try:
            self._client = Groq(api_key=config["api_key"])
        except Exception as exc:
            raise GroqServiceError(
                f"Could not initialize the Groq client ({type(exc).__name__})."
            ) from exc
        self._model = model

    def generate_response(self, prompt: str) -> str:
        if not prompt or not prompt.strip():
            raise ValueError("Prompt cannot be empty.")

        try:
            completion = self._client.chat.completions.create(
                messages=[{"role": "user", "content": prompt}],
                model=self._model,
            )
        except Exception as exc:
            raise GroqServiceError(
                f"Groq chat completion failed ({type(exc).__name__}). "
                "Check the API key, model availability, and network connection."
            ) from exc

        try:
            content = completion.choices[0].message.content
        except (AttributeError, IndexError, TypeError) as exc:
            raise GroqServiceError(
                "Groq returned a chat completion without usable text."
            ) from exc

        if not content:
            raise GroqServiceError("Groq returned an empty response.")

        return content