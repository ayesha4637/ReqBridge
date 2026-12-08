
"""Authentication and role-based authorization dependencies."""

from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer

from reqbridge.core.config import settings
from reqbridge.domain.entities.user import UserRole
from reqbridge.infrastructure.database.user_repository import UserRepository
from reqbridge.infrastructure.security.token_service import (
    decode_access_token,
)

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)],
) -> dict:
    """Retrieve the authenticated user from the JWT."""

    payload = decode_access_token(
        token,
        settings.jwt_secret_key,
    )

    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired authentication token.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user_id = payload.get("sub")

    user = UserRepository().get_by_id(user_id)

    if user is None or not user.get("is_active", False):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User account not found or inactive.",
        )

    return user


def require_roles(*allowed_roles: UserRole):
    """Restrict an endpoint to specified user roles."""

    def role_checker(
        current_user: Annotated[dict, Depends(get_current_user)],
    ) -> dict:

        if current_user["role"] not in [
            role.value for role in allowed_roles
        ]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission to perform this action.",
            )

        return current_user

    return role_checker
