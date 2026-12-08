
"""Project entity for ReqBridge."""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from uuid import uuid4


class ProjectStatus(str, Enum):
    ACTIVE = "active"
    COMPLETED = "completed"
    ARCHIVED = "archived"


@dataclass
class Project:
    name: str
    description: str
    client_id: str
    business_analyst_id: str | None = None
    id: str = field(default_factory=lambda: str(uuid4()))
    status: ProjectStatus = ProjectStatus.ACTIVE
    created_at: datetime = field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    def __post_init__(self):
        self.name = self.name.strip()
        self.description = self.description.strip()
        self.client_id = self.client_id.strip()

        if not self.name:
            raise ValueError("Project name cannot be empty.")

        if not self.description:
            raise ValueError("Project description cannot be empty.")

        if not self.client_id:
            raise ValueError("Client ID is required.")
