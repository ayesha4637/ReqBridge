
"""MongoDB repository for project management."""

from datetime import datetime, timezone

from reqbridge.domain.entities.project import Project
from reqbridge.infrastructure.database.mongodb import connect_to_mongodb


class ProjectRepository:

    def __init__(self):
        self.database = connect_to_mongodb()
        self.collection = self.database["projects"]

    def create(self, project: Project) -> str:
        self.collection.insert_one({
            "_id": project.id,
            "name": project.name,
            "description": project.description,
            "client_id": project.client_id,
            "business_analyst_id": project.business_analyst_id,
            "status": project.status.value,
            "created_at": project.created_at,
            "updated_at": project.created_at,
        })
        return project.id

    def _include_project_id(self, project: dict | None) -> dict | None:
        """Expose MongoDB's internal project ID to the API."""
        if project is None:
            return None

        project["project_id"] = str(project.pop("_id"))
        return project

    def get_by_id(self, project_id: str) -> dict | None:
        project = self.collection.find_one({"_id": project_id})
        return self._include_project_id(project)

    def get_by_client(self, client_id: str) -> list[dict]:
        projects = self.collection.find({"client_id": client_id})
        return [
            self._include_project_id(project)
            for project in projects
        ]

    def get_by_analyst(self, analyst_id: str) -> list[dict]:
        projects = self.collection.find({
            "business_analyst_id": analyst_id
        })
        return [
            self._include_project_id(project)
            for project in projects
        ]

    def get_all(self) -> list[dict]:
        projects = self.collection.find({})
        return [
            self._include_project_id(project)
            for project in projects
        ]

    def assign_analyst(
        self,
        project_id: str,
        analyst_id: str,
    ) -> bool:
        result = self.collection.update_one(
            {"_id": project_id},
            {"$set": {
                "business_analyst_id": analyst_id,
                "updated_at": datetime.now(timezone.utc),
            }},
        )
        return result.matched_count > 0

    def update_status(self, project_id: str, status: str) -> bool:
        result = self.collection.update_one(
            {"_id": project_id},
            {"$set": {
                "status": status,
                "updated_at": datetime.now(timezone.utc),
            }},
        )
        return result.matched_count > 0

    def delete(self, project_id: str) -> bool:
        result = self.collection.delete_one({"_id": project_id})
        return result.deleted_count > 0
