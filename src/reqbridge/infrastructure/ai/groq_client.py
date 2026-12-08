"""Reusable Groq LLM client for ReqBridge."""

import os

from groq import Groq, APIError, APIConnectionError

from reqbridge.core.exceptions import AIServiceError
from reqbridge.core.logger import get_logger


logger = get_logger(__name__)


class GroqAIClient:
    """Handles communication with the Groq API."""

    def __init__(self):
        api_key = os.getenv("GROQ_API_KEY")

        if not api_key:
            raise AIServiceError(
                "GROQ_API_KEY is missing from environment configuration."
            )

        self.model = os.getenv(
            "GROQ_MODEL",
            "openai/gpt-oss-20b",
        )

        self.client = Groq(
            api_key=api_key,
            timeout=60.0,
            max_retries=2,
        )

    def generate(
        self,
        messages: list[dict[str, str]],
        temperature: float = 0.2,
        max_tokens: int = 1500,
    ) -> str:
        """Generate a text response using Groq."""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
            )

            content = response.choices[0].message.content

            if not content or not content.strip():
                raise AIServiceError(
                    "Groq returned an empty response."
                )

            return content.strip()

        except AIServiceError:
            raise

        except (APIError, APIConnectionError) as error:
            logger.exception("Groq API request failed.")

            raise AIServiceError(
                "Unable to generate an AI response. "
                "Check Groq availability and API configuration."
            ) from error
