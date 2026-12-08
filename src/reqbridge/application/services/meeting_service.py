
"""Business logic for meeting recording and AI requirement extraction."""

from reqbridge.domain.entities.meeting import (
    Meeting,
    MeetingStatus,
)
from reqbridge.domain.entities.requirement import Requirement

from reqbridge.application.services.requirement_analysis_service import (
    RequirementAnalysisService,
)

from reqbridge.infrastructure.ai.requirement_extractor import (
    RequirementExtractor,
)
from reqbridge.infrastructure.audio.audio_transcriber import (
    GroqAudioTranscriber,
)
from reqbridge.infrastructure.database.meeting_repository import (
    MeetingRepository,
)


class MeetingService:
    """Manages meetings, transcription, and requirement extraction."""

    def __init__(
        self,
        repository=None,
        transcriber=None,
        extractor=None,
        analysis_service=None,
    ):
        self.repository = repository or MeetingRepository()
        self.transcriber = transcriber or GroqAudioTranscriber()
        self.extractor = extractor or RequirementExtractor()
        self.analysis_service = (
            analysis_service or RequirementAnalysisService()
        )

    def upload_meeting(
        self,
        project_id: str,
        uploaded_by: str,
        filename: str,
        audio_file,
        language: str | None = None,
    ) -> dict:
        """Transcribe meeting audio and extract analyzed requirements."""

        meeting = Meeting(
            project_id=project_id,
            uploaded_by=uploaded_by,
            filename=filename,
            language=language,
        )

        # Step 1: Transcribe audio.
        transcript = self.transcriber.transcribe(
            audio_file=audio_file,
            filename=filename,
            language=language,
        )

        meeting.transcript = transcript
        meeting.status = MeetingStatus.TRANSCRIBED

        # Step 2: Save meeting and transcript.
        self.repository.create(meeting)

        # Step 3: Extract requirements using Groq LLM.
        extracted_requirements = self.extractor.extract(transcript)

        # Step 4: Analyze and save each extracted requirement.
        saved_requirements = []

        for item in extracted_requirements:
            description = item["description"].strip()

            if not description:
                continue

            requirement = Requirement(
                description=description,
                language="english",
                created_by=uploaded_by,
            )

            quality = self.analysis_service.submit_requirement(
                requirement
            )

            saved_requirements.append(
                {
                    "requirement_id": str(requirement.id),
                    "description": requirement.description,
                    "type": item["type"],
                    "source": item.get("source", ""),
                    "issues": item.get("issues", []),
                    "is_vague": quality.is_vague,
                    "is_incomplete": quality.is_incomplete,
                    "is_duplicate": quality.is_duplicate,
                    "is_conflicting": quality.is_conflicting,
                    "ethical_category": quality.ethical_category,
                    "status": requirement.status.value,
                }
            )

        # Step 5: Return complete processing result.
        return {
            "meeting_id": meeting.id,
            "project_id": meeting.project_id,
            "filename": meeting.filename,
            "transcript": meeting.transcript,
            "language": meeting.language,
            "status": meeting.status.value,
            "extracted_requirements_count": len(saved_requirements),
            "extracted_requirements": saved_requirements,
        }

    def get_project_meetings(
        self,
        project_id: str,
    ) -> list[dict]:
        return self.repository.get_by_project(project_id)

    def get_meeting(
        self,
        meeting_id: str,
    ) -> dict | None:
        return self.repository.get_by_id(meeting_id)

    def delete_meeting(
        self,
        meeting_id: str,
    ) -> bool:
        return self.repository.delete(meeting_id)

    def mark_as_reviewed(
        self,
        meeting_id: str,
    ) -> bool:
        return self.repository.update_status(
            meeting_id,
            MeetingStatus.REVIEWED,
        )
