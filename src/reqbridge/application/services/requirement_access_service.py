
"""Access policies for requirement operations."""

from typing import Any


class RequirementAccessService:
    """Checks whether a user can perform actions on a requirement."""

    ADMINISTRATOR = "administrator"
    BUSINESS_ANALYST = "business_analyst"
    CLIENT = "client"

    @staticmethod
    def _user_id(user: dict[str, Any]) -> str:
        return str(user.get("id") or user.get("_id") or "")

    @staticmethod
    def _owner_id(requirement: dict[str, Any]) -> str:
        return str(requirement.get("created_by") or "")

    @staticmethod
    def _role(user: dict[str, Any]) -> str:
        return str(user.get("role", "")).lower()

    def can_view(
        self,
        user: dict[str, Any],
        requirement: dict[str, Any],
    ) -> bool:
        role = self._role(user)

        if role in {self.ADMINISTRATOR, self.BUSINESS_ANALYST}:
            return True

        if role == self.CLIENT:
            return self._user_id(user) == self._owner_id(requirement)

        return False

    def can_edit(
        self,
        user: dict[str, Any],
        requirement: dict[str, Any],
    ) -> bool:
        role = self._role(user)

        if role == self.ADMINISTRATOR:
            return True

        if role == self.CLIENT:
            is_owner = (
                self._user_id(user) == self._owner_id(requirement)
            )
            is_pending = requirement.get("status") == "pending"
            return is_owner and is_pending

        return False

    def can_change_status(
        self,
        user: dict[str, Any],
        requirement: dict[str, Any],
    ) -> bool:
        role = self._role(user)

        if role in {self.ADMINISTRATOR, self.BUSINESS_ANALYST}:
            return True

        return False

    def can_delete(
        self,
        user: dict[str, Any],
        requirement: dict[str, Any],
    ) -> bool:
        role = self._role(user)

        if role == self.ADMINISTRATOR:
            return True

        if role == self.CLIENT:
            is_owner = (
                self._user_id(user) == self._owner_id(requirement)
            )
            is_pending = requirement.get("status") == "pending"
            return is_owner and is_pending

        return False
