
"""Business logic for ReqBridge projects."""

from reqbridge.domain.entities.project import Project, ProjectStatus
from reqbridge.domain.entities.user import UserRole
from reqbridge.infrastructure.database.project_repository import (
    ProjectRepository,
)
from reqbridge.infrastructure.database.user_repository import UserRepository


class ProjectService:

    def __init__(self):
        self.repository = ProjectRepository()
        self.user_repository = UserRepository()

    def create_project(
        self,
        name: str,
        description: str,
        client_id: str,
    ) -> str:
        client = self.user_repository.get_by_id(client_id)

        if client is None or client["role"] != UserRole.CLIENT.value:
            raise ValueError("Valid client account required.")

        project = Project(
            name=name,
            description=description,
            client_id=client_id,
        )

        return self.repository.create(project)

    def assign_analyst(
        self,
        project_id: str,
        analyst_id: str,
    ) -> bool:
        analyst = self.user_repository.get_by_id(analyst_id)

        if (
            analyst is None
            or analyst["role"] != UserRole.BUSINESS_ANALYST.value
        ):
            raise ValueError("Valid Business Analyst account required.")

        if self.repository.get_by_id(project_id) is None:
            return False

        return self.repository.assign_analyst(
            project_id,
            analyst_id,
        )

    def get_project(self, project_id: str) -> dict | None:
        return self.repository.get_by_id(project_id)

    def get_client_projects(self, client_id: str) -> list[dict]:
        return self.repository.get_by_client(client_id)

    def get_analyst_projects(self, analyst_id: str) -> list[dict]:
        return self.repository.get_by_analyst(analyst_id)

    def get_all_projects(self) -> list[dict]:
        return self.repository.get_all()

    def update_status(
        self,
        project_id: str,
        status: str,
    ) -> bool:
        allowed = {item.value for item in ProjectStatus}

        if status not in allowed:
            raise ValueError("Invalid project status.")

        return self.repository.update_status(project_id, status)

    def delete_project(self, project_id: str) -> bool:
        return self.repository.delete(project_id)
