
"""Requirement entity for ReqBridge."""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from uuid import UUID, uuid4


class RequirementStatus(Enum):
    """Available requirement statuses."""

    PENDING = "pending"
    UNDER_REVIEW = "under_review"
    APPROVED = "approved"
    REJECTED = "rejected"


@dataclass
class Requirement:
    """Represents an individual software requirement."""

    description: str
    language: str
    id: UUID = field(default_factory=uuid4)
    status: RequirementStatus = RequirementStatus.PENDING
    created_at: datetime = field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
    created_by: str | None = None

    def __post_init__(self) -> None:
        """Validate requirement information."""

        self.description = self.description.strip()
        self.language = self.language.strip().lower()

        if not self.description:
            raise ValueError("Requirement description cannot be empty.")

        if self.language not in {"english", "urdu"}:
            raise ValueError("Language must be English or Urdu.")

        if self.created_by is not None:
            self.created_by = str(self.created_by).strip()
            if not self.created_by:
                raise ValueError("Creator ID cannot be empty.")
