
"""Authentication API routes."""

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, EmailStr, Field

from reqbridge.domain.entities.user import UserRole
from reqbridge.application.services.authentication_service import (
    AuthenticationService,
)

router = APIRouter(prefix="/auth", tags=["Authentication"])


class RegisterRequest(BaseModel):
    full_name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


@router.post("/register", status_code=status.HTTP_201_CREATED)
def register(data: RegisterRequest):
    """Register a new client account."""

    service = AuthenticationService()

    try:
        result = service.register_user(
            full_name=data.full_name,
            email=str(data.email),
            password=data.password,
            role=UserRole.CLIENT,
        )
        return result

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc


@router.post("/login")
def login(data: LoginRequest):
    """Authenticate a user and return an access token."""

    service = AuthenticationService()

    try:
        return service.login(
            email=str(data.email),
            password=data.password,
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        ) from exc
