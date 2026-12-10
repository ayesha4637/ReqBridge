
"""Reusable Groq LLM client for ReqBridge."""

import os

from groq import Groq, APIError, APIConnectionError, APITimeoutError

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

        if not messages:
            raise AIServiceError(
                "At least one message is required for AI generation."
            )

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
            )

            if not response.choices:
                raise AIServiceError(
                    "Groq returned no response choices."
                )

            content = response.choices[0].message.content

            if not isinstance(content, str) or not content.strip():
                raise AIServiceError(
                    "Groq returned an empty response."
                )

            logger.info(
                "Groq response generated successfully using model %s.",
                self.model,
            )

            return content.strip()

        except AIServiceError:
            raise

        except (APIConnectionError, APITimeoutError) as error:
            logger.exception("Groq connection or timeout error.")

            raise AIServiceError(
                "Unable to connect to Groq. Please try again."
            ) from error

        except APIError as error:
            logger.exception("Groq API request failed.")

            raise AIServiceError(
                "Groq API request failed. Check API availability and configuration."
            ) from error

        except Exception as error:
            logger.exception("Unexpected Groq client error.")

            raise AIServiceError(
                "An unexpected error occurred during AI generation."
            ) from error
