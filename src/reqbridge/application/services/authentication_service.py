"""Authentication service for ReqBridge."""

from pymongo.errors import DuplicateKeyError

from reqbridge.core.config import settings
from reqbridge.domain.entities.user import User, UserRole
from reqbridge.infrastructure.database.user_repository import UserRepository
from reqbridge.infrastructure.security.password_hasher import (
    hash_password,
    verify_password,
)
from reqbridge.infrastructure.security.token_service import create_access_token


class AuthenticationService:
    """Handles user registration and login."""

    def __init__(self, repository=None):
        self.repository = repository or UserRepository()

    def register_user(
        self,
        full_name: str,
        email: str,
        password: str,
        role: UserRole = UserRole.CLIENT,
    ) -> dict:
        if not password or len(password) < 8:
            raise ValueError(
                "Password must contain at least 8 characters."
            )

        user = User(
            full_name=full_name,
            email=email,
            password_hash=hash_password(password),
            role=role,
        )

        try:
            self.repository.create(user)
        except DuplicateKeyError as exc:
            raise ValueError(
                "An account with this email already exists."
            ) from exc

        return {
            "id": str(user.id),
            "full_name": user.full_name,
            "email": user.email,
            "role": user.role.value,
            "is_active": user.is_active,
        }

    def login(self, email: str, password: str) -> dict:
        if not email or not password:
            raise ValueError("Email and password are required.")

        user = self.repository.get_by_email(email)

        if user is None:
            raise ValueError("Invalid email or password.")

        if not verify_password(password, user["password_hash"]):
            raise ValueError("Invalid email or password.")

        if not user["is_active"]:
            raise ValueError("This account is inactive.")

        token = create_access_token(
            user_id=str(user["_id"]),
            role=user["role"],
            secret_key=settings.jwt_secret_key,
        )

        return {
            "access_token": token,
            "token_type": "bearer",
        }
