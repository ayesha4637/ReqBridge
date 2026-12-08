
"""MongoDB repository for requirement clarifications."""

from datetime import datetime, timezone

from reqbridge.infrastructure.database.mongodb import connect_to_mongodb


class ClarificationRepository:
    """Stores and retrieves clarification questions and answers."""

    def __init__(self):
        self.database = connect_to_mongodb()
        self.collection = self.database["clarifications"]

    def save(self, clarification: dict) -> None:
        self.collection.insert_one(clarification)

    def get_by_id(self, clarification_id: str) -> dict | None:
        return self.collection.find_one(
            {"clarification_id": clarification_id},
            {"_id": 0},
        )

    def get_by_requirement(self, requirement_id: str) -> list[dict]:
        return list(
            self.collection.find(
                {"requirement_id": requirement_id},
                {"_id": 0},
            )
        )

    def get_pending(self, requirement_id: str) -> list[dict]:
        return list(
            self.collection.find(
                {
                    "requirement_id": requirement_id,
                    "status": "pending",
                },
                {"_id": 0},
            )
        )

    def submit_answer(
        self,
        clarification_id: str,
        answer: str,
    ) -> bool:
        result = self.collection.update_one(
            {
                "clarification_id": clarification_id,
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
