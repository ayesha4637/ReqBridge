
"""Meeting entity for ReqBridge."""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from uuid import uuid4


class MeetingStatus(str, Enum):
    UPLOADED = "uploaded"
    TRANSCRIBED = "transcribed"
    REVIEWED = "reviewed"


@dataclass
class Meeting:
    project_id: str
    uploaded_by: str
    filename: str
    transcript: str = ""
    language: str | None = None
    status: MeetingStatus = MeetingStatus.UPLOADED
    id: str = field(default_factory=lambda: str(uuid4()))
    created_at: datetime = field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
    updated_at: datetime = field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    def __post_init__(self):
        self.project_id = self.project_id.strip()
        self.uploaded_by = self.uploaded_by.strip()
        self.filename = self.filename.strip()

        if not self.project_id:
            raise ValueError("Project ID is required.")

        if not self.uploaded_by:
            raise ValueError("Uploader ID is required.")

        if not self.filename:
            raise ValueError("Meeting filename is required.")

        if self.language is not None:
            self.language = self.language.strip().lower()

            if self.language not in {"en", "ur"}:
                raise ValueError("Language must be 'en', 'ur', or None.")
