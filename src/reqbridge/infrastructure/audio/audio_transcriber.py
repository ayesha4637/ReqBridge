
"""Audio transcription service using Groq Whisper."""

import os
from typing import BinaryIO

from groq import (
    Groq,
    APIError,
    APIConnectionError,
)

from reqbridge.core.exceptions import (
    AudioProcessingError,
    ConfigurationError,
)
from reqbridge.core.logger import get_logger


logger = get_logger(__name__)


class GroqAudioTranscriber:
    """Transcribes English and Urdu meeting recordings."""

    SUPPORTED_FORMATS = {
        ".mp3",
        ".wav",
        ".m4a",
    }

    SUPPORTED_LANGUAGES = {
        "en",
        "ur",
    }

    MAX_FILE_SIZE = 25 * 1024 * 1024

    def __init__(self, client=None):
        """Initialize the Groq transcription client."""

        if client is not None:
            self.client = client
            return

        api_key = os.getenv("GROQ_API_KEY")

        if not api_key:
            raise ConfigurationError(
                "GROQ_API_KEY is missing from environment configuration."
            )

        self.client = Groq(
            api_key=api_key,
            timeout=120.0,
            max_retries=2,
        )

        self.model = os.getenv(
            "GROQ_WHISPER_MODEL",
            "whisper-large-v3",
        )

    def transcribe(
        self,
        audio_file: BinaryIO,
        filename: str,
        language: str | None = None,
    ) -> str:
        """Convert an uploaded audio recording into text."""

        if not audio_file:
            raise AudioProcessingError(
                "Audio file is required."
            )

        extension = os.path.splitext(filename)[1].lower()

        if extension not in self.SUPPORTED_FORMATS:
            raise AudioProcessingError(
                "Unsupported audio format. "
                "Supported formats are MP3, WAV and M4A."
            )

        if language is not None and language not in self.SUPPORTED_LANGUAGES:
            raise AudioProcessingError(
                "Unsupported language. Use 'en', 'ur', "
                "or None for automatic detection."
            )

        try:
            audio_file.seek(0)
            audio_content = audio_file.read()

            if not audio_content:
                raise AudioProcessingError(
                    "Uploaded audio file is empty."
                )

            if len(audio_content) > self.MAX_FILE_SIZE:
                raise AudioProcessingError(
                    "Audio file exceeds the maximum size of 25 MB."
                )

            response = self.client.audio.transcriptions.create(
                model=getattr(
                    self,
                    "model",
                    os.getenv(
                        "GROQ_WHISPER_MODEL",
                        "whisper-large-v3",
                    ),
                ),
                file=(filename, audio_content),
                language=language,
                response_format="text",
                temperature=0.0,
            )

            transcript = (
                response
                if isinstance(response, str)
                else getattr(response, "text", "")
            )

            if not transcript or not transcript.strip():
                raise AudioProcessingError(
                    "No speech could be transcribed from the audio."
                )

            logger.info(
                "Audio transcription completed successfully: %s",
                filename,
            )

            return transcript.strip()

        except AudioProcessingError:
            raise

        except (APIError, APIConnectionError) as error:
            logger.exception(
                "Groq audio transcription request failed."
            )

            raise AudioProcessingError(
                "Unable to transcribe audio. "
                "Check Groq API availability and configuration."
            ) from error

        except Exception as error:
            logger.exception(
                "Unexpected audio processing error."
            )

            raise AudioProcessingError(
                "An unexpected error occurred during audio processing."
            ) from error
