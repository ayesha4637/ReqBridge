
"""MongoDB repository for user management."""

from datetime import datetime, timezone

from reqbridge.domain.entities.user import User, UserRole
from reqbridge.infrastructure.database.mongodb import connect_to_mongodb


class UserRepository:
    """Handles user storage and retrieval."""

    def __init__(self):
        self.database = connect_to_mongodb()
        self.collection = self.database["users"]
        self.collection.create_index("email", unique=True)

    @staticmethod
    def _user_document(user: User) -> dict:
        return {
            "_id": str(user.id),
            "full_name": user.full_name,
            "email": user.email,
            "password_hash": user.password_hash,
            "role": user.role.value,
            "is_active": user.is_active,
            "created_at": user.created_at,
        }

    def create(self, user: User) -> str:
        self.collection.insert_one(self._user_document(user))
        return str(user.id)

    def get_by_email(self, email: str) -> dict | None:
        return self.collection.find_one(
            {"email": email.strip().lower()}
        )

    def get_by_id(self, user_id: str) -> dict | None:
        user = self.collection.find_one(
            {"_id": user_id},
            {"password_hash": 0},
        )

        if user is None:
            return None

        user["id"] = str(user.pop("_id"))
        return user

    def get_all(self) -> list[dict]:
        users = list(
            self.collection.find(
                {},
                {"_id": 0, "password_hash": 0},
            )
        )
        return users

    def update_role(self, user_id: str, role: UserRole) -> bool:
        result = self.collection.update_one(
            {"_id": user_id},
            {"$set": {"role": role.value}},
        )
        return result.matched_count > 0

    def update_active_status(
        self,
        user_id: str,
        is_active: bool,
    ) -> bool:
        result = self.collection.update_one(
            {"_id": user_id},
            {
                "$set": {
                    "is_active": is_active,
                    "updated_at": datetime.now(timezone.utc),
                }
            },
        )
        return result.matched_count > 0

    def delete(self, user_id: str) -> bool:
        result = self.collection.delete_one({"_id": user_id})
        return result.deleted_count > 0
