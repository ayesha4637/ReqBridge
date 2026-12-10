
"""MongoDB repository for requirement management."""

from datetime import datetime, timezone

from reqbridge.domain.entities.requirement import Requirement
from reqbridge.domain.entities.requirement_quality import RequirementQuality
from reqbridge.infrastructure.database.mongodb import connect_to_mongodb


class RequirementRepository:
    """Handles requirement storage and retrieval."""

    def __init__(self):
        self.database = connect_to_mongodb()
        self.collection = self.database["requirements"]

    @staticmethod
    def _quality_document(quality: RequirementQuality) -> dict:
        return {
            "is_vague": quality.is_vague,
            "is_incomplete": quality.is_incomplete,
            "is_duplicate": quality.is_duplicate,
            "is_conflicting": quality.is_conflicting,
            "requirement_type": getattr(quality, "requirement_type", None),
            "ethical_category": getattr(quality, "ethical_category", None),
            "issues": quality.issues,
        }

    @staticmethod
    def _serialize(document: dict | None) -> dict | None:
        if document is None:
            return None

        document = dict(document)
        requirement_id = document.pop("_id", None)

        if requirement_id is not None:
            document["requirement_id"] = str(requirement_id)

        return document

    def save(
        self,
        requirement: Requirement,
        quality: RequirementQuality,
        created_by: str | None = None,
        project_id: str | None = None,
        meeting_id: str | None = None,
    ) -> str:

        owner_id = created_by or requirement.created_by

        document = {
            "_id": str(requirement.id),
            "description": requirement.description,
            "language": requirement.language,
            "status": requirement.status.value,
            "created_at": requirement.created_at,
            "created_by": str(owner_id) if owner_id else None,
            "project_id": str(project_id) if project_id else None,
            "meeting_id": str(meeting_id) if meeting_id else None,
            "quality_analysis": self._quality_document(quality),
        }

        self.collection.insert_one(document)
        return str(requirement.id)

    def get_all(
        self,
        owner_id: str | None = None,
        project_id: str | None = None,
        meeting_id: str | None = None,
    ) -> list[dict]:

        query = {}

        if owner_id is not None:
            query["created_by"] = str(owner_id)

        if project_id is not None:
            query["project_id"] = str(project_id)

        if meeting_id is not None:
            query["meeting_id"] = str(meeting_id)

        return [
            self._serialize(document)
            for document in self.collection.find(query)
        ]

    def get_by_id(
        self,
        requirement_id: str,
        owner_id: str | None = None,
    ) -> dict | None:

        query = {"_id": str(requirement_id)}

        if owner_id is not None:
            query["created_by"] = str(owner_id)

        return self._serialize(self.collection.find_one(query))

    def get_by_project(self, project_id: str) -> list[dict]:
        return self.get_all(project_id=project_id)

    def get_by_meeting(self, meeting_id: str) -> list[dict]:
        return self.get_all(meeting_id=meeting_id)

    def get_descriptions_except(
        self,
        requirement_id: str,
        project_id: str | None = None,
    ) -> list[str]:

        query = {"_id": {"$ne": str(requirement_id)}}

        if project_id is not None:
            query["project_id"] = str(project_id)

        documents = self.collection.find(
            query,
            {"description": 1, "_id": 0},
        )

        return [
            item["description"]
            for item in documents
            if item.get("description")
        ]

    def update_status(
        self,
        requirement_id: str,
        new_status: str,
        owner_id: str | None = None,
    ) -> bool:

        query = {"_id": str(requirement_id)}

        if owner_id is not None:
            query["created_by"] = str(owner_id)

        result = self.collection.update_one(
            query,
            {"$set": {"status": new_status}},
        )

        return result.matched_count > 0

    def update_requirement(
        self,
        requirement_id: str,
        description: str,
        language: str,
        quality: RequirementQuality,
        owner_id: str | None = None,
    ) -> bool:

        query = {"_id": str(requirement_id)}

        if owner_id is not None:
            query["created_by"] = str(owner_id)

        result = self.collection.update_one(
            query,
            {
                "$set": {
                    "description": description,
                    "language": language,
                    "quality_analysis": self._quality_document(quality),
                    "updated_at": datetime.now(timezone.utc),
                }
            },
        )

        return result.matched_count > 0

    def save_clarification_result(
        self,
        requirement_id: str,
        clarified_description: str,
        quality: RequirementQuality,
        owner_id: str | None = None,
    ) -> bool:

        query = {"_id": str(requirement_id)}

        if owner_id is not None:
            query["created_by"] = str(owner_id)

        result = self.collection.update_one(
            query,
            {
                "$set": {
                    "clarified_description": clarified_description,
                    "clarification_completed_at": datetime.now(timezone.utc),
                    "quality_analysis": self._quality_document(quality),
                    "updated_at": datetime.now(timezone.utc),
                }
            },
        )

        return result.matched_count > 0

    def delete(
        self,
        requirement_id: str,
        owner_id: str | None = None,
    ) -> bool:

        query = {"_id": str(requirement_id)}

        if owner_id is not None:
            query["created_by"] = str(owner_id)

        result = self.collection.delete_one(query)

        return result.deleted_count > 0
