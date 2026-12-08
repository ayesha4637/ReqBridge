
"""Administrator endpoints for user management."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel

from reqbridge.domain.entities.user import UserRole
from reqbridge.infrastructure.database.user_repository import UserRepository
from reqbridge.presentation.api.dependencies import require_roles

router = APIRouter(prefix="/users", tags=["User Management"])

AdminUser = Annotated[
    dict,
    Depends(require_roles(UserRole.ADMINISTRATOR)),
]


class RoleUpdate(BaseModel):
    role: UserRole


class UserStatusUpdate(BaseModel):
    is_active: bool


@router.get("/")
def list_users(current_user: AdminUser):
    """List all users. Administrator only."""
    return UserRepository().get_all()


@router.patch("/{user_id}/role")
def update_user_role(
    user_id: str,
    data: RoleUpdate,
    current_user: AdminUser,
):
    """Update a user's role."""
    updated = UserRepository().update_role(
        user_id,
        data.role,
    )

    if not updated:
        raise HTTPException(
            status_code=404,
            detail="User not found.",
        )

    return {
        "message": "User role updated successfully.",
        "user_id": user_id,
        "role": data.role.value,
    }


@router.patch("/{user_id}/status")
def update_user_status(
    user_id: str,
    data: UserStatusUpdate,
    current_user: AdminUser,
):
    """Activate or deactivate a user."""
    if current_user["_id"] == user_id and not data.is_active:
        raise HTTPException(
            status_code=400,
            detail="You cannot deactivate your own account.",
        )

    updated = UserRepository().update_active_status(
        user_id,
        data.is_active,
    )

    if not updated:
        raise HTTPException(
            status_code=404,
            detail="User not found.",
        )

    return {
        "message": "User status updated successfully.",
        "user_id": user_id,
        "is_active": data.is_active,
    }

