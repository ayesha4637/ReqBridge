
"""MongoDB repository for requirement clarifications."""

from datetime import datetime, timezone

from reqbridge.infrastructure.database.mongodb import connect_to_mongodb


class ClarificationRepository:
    """Stores and retrieves clarification questions and answers."""

    def __init__(self):
        self.database = connect_to_mongodb()
        self.collection = self.database["clarifications"]

    def save(self, clarification: dict) -> None:
        """Save a new clarification question."""

        self.collection.insert_one(clarification)

    def get_by_id(self, clarification_id: str) -> dict | None:
        """Retrieve a clarification by its ID."""

        return self.collection.find_one(
            {"clarification_id": str(clarification_id)},
            {"_id": 0},
        )

    def get_by_requirement(
        self,
        requirement_id: str,
    ) -> list[dict]:
        """Retrieve all clarifications for a requirement."""

        return list(
            self.collection.find(
                {"requirement_id": str(requirement_id)},
                {"_id": 0},
            ).sort("created_at", 1)
        )

    def get_pending(
        self,
        requirement_id: str,
    ) -> list[dict]:
        """Retrieve unanswered clarification questions."""

        return list(
            self.collection.find(
                {
                    "requirement_id": str(requirement_id),
                    "status": "pending",
                },
                {"_id": 0},
            ).sort("created_at", 1)
        )

    def submit_answer(
        self,
        clarification_id: str,
        answer: str,
    ) -> bool:
        """Save an answer only if the question is still pending."""

        answer = answer.strip()

        if not answer:
            return False

        result = self.collection.update_one(
            {
                "clarification_id": str(clarification_id),
                "status": "pending",
            },
            {
                "$set": {
                    "answer": answer,
                    "status": "answered",
                    "answered_at": datetime.now(timezone.utc),
                }
            },
        )

        return result.modified_count > 0

    def verify_answer(
        self,
        clarification_id: str,
        verified_by: str,
    ) -> bool:
        """Verify an answered clarification and record the administrator."""

        result = self.collection.update_one(
            {
                "clarification_id": str(clarification_id),
                "status": "answered",
            },
            {
                "$set": {
                    "status": "verified",
                    "verified_at": datetime.now(timezone.utc),
                    "verified_by": str(verified_by),
                }
            },
        )

        return result.modified_count > 0


    def delete_by_requirement(
        self,
        requirement_id: str,
    ) -> int:
        """Delete all clarification questions for a requirement."""

        result = self.collection.delete_many(
            {"requirement_id": str(requirement_id)}
        )

        return result.deleted_count

