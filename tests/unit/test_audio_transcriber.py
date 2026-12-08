
"""Unit tests for Groq audio transcription."""

from io import BytesIO
from types import SimpleNamespace

import pytest

from reqbridge.core.exceptions import (
    AudioProcessingError,
    ConfigurationError,
)
from reqbridge.infrastructure.audio.audio_transcriber import (
    GroqAudioTranscriber,
)


class FakeTranscriptionEndpoint:

    def __init__(self, response_text="This is a test transcript."):
        self.response_text = response_text
        self.called_with = None

    def create(self, **kwargs):
        self.called_with = kwargs
        return SimpleNamespace(text=self.response_text)


class FakeGroqClient:

    def __init__(self, response_text="This is a test transcript."):
        self.audio = SimpleNamespace(
            transcriptions=FakeTranscriptionEndpoint(response_text)
        )


def make_transcriber(response_text="This is a test transcript."):
    client = FakeGroqClient(response_text)
    transcriber = GroqAudioTranscriber(client=client)
    return transcriber, client


def test_transcribe_returns_transcript():
    transcriber, _ = make_transcriber()

    result = transcriber.transcribe(
        BytesIO(b"fake audio content"),
        "meeting.wav",
    )

    assert result == "This is a test transcript."


def test_transcribe_supports_urdu():
    transcriber, client = make_transcriber()

    transcriber.transcribe(
        BytesIO(b"fake audio content"),
        "meeting.mp3",
        language="ur",
    )

    assert client.audio.transcriptions.called_with["language"] == "ur"


def test_transcribe_allows_automatic_language_detection():
    transcriber, client = make_transcriber()

    transcriber.transcribe(
        BytesIO(b"fake audio content"),
        "meeting.wav",
    )

    assert client.audio.transcriptions.called_with["language"] is None


def test_transcribe_rejects_unsupported_format():
    transcriber, _ = make_transcriber()

    with pytest.raises(AudioProcessingError):
        transcriber.transcribe(
            BytesIO(b"audio"),
            "meeting.txt",
        )


def test_transcribe_rejects_empty_file():
    transcriber, _ = make_transcriber()

    with pytest.raises(AudioProcessingError):
        transcriber.transcribe(
            BytesIO(b""),
            "meeting.wav",
        )


def test_transcribe_rejects_unsupported_language():
    transcriber, _ = make_transcriber()

    with pytest.raises(AudioProcessingError):
        transcriber.transcribe(
            BytesIO(b"audio"),
            "meeting.wav",
            language="fr",
        )


def test_transcribe_rejects_empty_transcription():
    transcriber, _ = make_transcriber(response_text="")

    with pytest.raises(AudioProcessingError):
        transcriber.transcribe(
            BytesIO(b"audio"),
            "meeting.wav",
        )


def test_transcribe_rejects_oversized_file():
    transcriber, _ = make_transcriber()

    audio = BytesIO(
        b"x" * (GroqAudioTranscriber.MAX_FILE_SIZE + 1)
    )

    with pytest.raises(AudioProcessingError):
        transcriber.transcribe(audio, "meeting.wav")


def test_missing_api_key_raises_configuration_error(monkeypatch):
    monkeypatch.delenv("GROQ_API_KEY", raising=False)

    with pytest.raises(ConfigurationError):
        GroqAudioTranscriber()
