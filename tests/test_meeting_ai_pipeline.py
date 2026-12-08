from types import SimpleNamespace

from reqbridge.application.services.meeting_service import MeetingService


def test_meeting_upload_transcribes_extracts_and_analyzes_requirements():
    class FakeRepository:
        def __init__(self):
            self.saved_meetings = []

        def create(self, meeting):
            self.saved_meetings.append(meeting)
            return meeting.id

    class FakeTranscriber:
        def transcribe(self, **kwargs):
            assert kwargs["filename"] == "meeting.wav"
            return "The system shall allow users to log in."

    class FakeExtractor:
        def extract(self, transcript):
            assert transcript == "The system shall allow users to log in."
            return [
                {
                    "description": "The system shall allow users to log in.",
                    "type": "Functional",
                    "source": "Users need login functionality.",
                    "issues": [],
                }
            ]

    class FakeAnalysisService:
        def __init__(self):
            self.submitted = []

        def submit_requirement(self, requirement):
            self.submitted.append(requirement)
            return SimpleNamespace(
                is_vague=False,
                is_incomplete=False,
                is_duplicate=False,
                is_conflicting=False,
                ethical_category="none",
            )

    repository = FakeRepository()
    analysis_service = FakeAnalysisService()

    service = MeetingService(
        repository=repository,
        transcriber=FakeTranscriber(),
        extractor=FakeExtractor(),
        analysis_service=analysis_service,
    )

    result = service.upload_meeting(
        project_id="project-test-01",
        uploaded_by="user-test-01",
        filename="meeting.wav",
        audio_file=b"fake-audio-data",
        language="en",
    )

    # Meeting and transcript are saved.
    assert len(repository.saved_meetings) == 1
    assert repository.saved_meetings[0].transcript == (
        "The system shall allow users to log in."
    )

    # Extracted requirement is analyzed and submitted.
    assert len(analysis_service.submitted) == 1
    assert analysis_service.submitted[0].description == (
        "The system shall allow users to log in."
    )

    # Final processing response is correct.
    assert result["extracted_requirements_count"] == 1
    assert len(result["extracted_requirements"]) == 1
    assert result["extracted_requirements"][0]["type"] == "Functional"
    assert result["extracted_requirements"][0]["is_vague"] is False
    assert result["extracted_requirements"][0]["is_incomplete"] is False
    assert result["status"] == "transcribed"
