
"""MongoDB repository for meeting records."""

from datetime import datetime, timezone

from reqbridge.domain.entities.meeting import (
    Meeting,
    MeetingStatus,
)
from reqbridge.infrastructure.database.mongodb import connect_to_mongodb


class MeetingRepository:
    """Handles meeting storage and retrieval."""

    def __init__(self):
        self.database = connect_to_mongodb()
        self.collection = self.database["meetings"]

    def create(self, meeting: Meeting) -> str:
        """Store a new meeting record."""

        self.collection.insert_one({
            "_id": meeting.id,
            "project_id": meeting.project_id,
            "uploaded_by": meeting.uploaded_by,
            "filename": meeting.filename,
            "transcript": meeting.transcript,
            "language": meeting.language,
            "status": meeting.status.value,
            "created_at": meeting.created_at,
            "updated_at": meeting.updated_at,
        })

        return meeting.id

    def get_by_id(self, meeting_id: str) -> dict | None:
        """Retrieve a meeting by its ID."""

        return self.collection.find_one(
            {"_id": meeting_id},
            {"_id": 0},
        )

    def get_by_project(self, project_id: str) -> list[dict]:
        """Retrieve all meetings associated with a project."""

        return list(
            self.collection.find(
                {"project_id": project_id},
                {"_id": 0},
            )
        )

    def update_transcript(
        self,
        meeting_id: str,
        transcript: str,
        language: str | None,
    ) -> bool:
        """Save transcript and update meeting status."""

        result = self.collection.update_one(
            {"_id": meeting_id},
            {
                "$set": {
                    "transcript": transcript,
                    "language": language,
                    "status": MeetingStatus.TRANSCRIBED.value,
                    "updated_at": datetime.now(timezone.utc),
                }
            },
        )

        return result.matched_count > 0

    def update_status(
        self,
        meeting_id: str,
        status: MeetingStatus,
    ) -> bool:
        """Update meeting status."""

        result = self.collection.update_one(
            {"_id": meeting_id},
            {
                "$set": {
                    "status": status.value,
                    "updated_at": datetime.now(timezone.utc),
                }
            },
        )

        return result.matched_count > 0

    def delete(self, meeting_id: str) -> bool:
        """Delete a meeting record."""

        result = self.collection.delete_one(
            {"_id": meeting_id}
        )

        return result.deleted_count > 0
