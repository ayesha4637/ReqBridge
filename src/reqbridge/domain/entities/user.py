from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from uuid import uuid4

from email_validator import EmailNotValidError, validate_email


class UserRole(str, Enum):
    ADMINISTRATOR = "administrator"
    BUSINESS_ANALYST = "business_analyst"
    CLIENT = "client"


@dataclass
class User:
    full_name: str
    email: str
    password_hash: str
    role: UserRole = UserRole.CLIENT
    is_active: bool = True
    id: str = field(default_factory=lambda: str(uuid4()))
    created_at: datetime = field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    def __post_init__(self):
        self.full_name = self.full_name.strip()

        if not self.full_name:
            raise ValueError("Full name cannot be empty.")

        self.email = self.email.strip().lower()

        try:
            validated_email = validate_email(
                self.email,
                check_deliverability=False
            )
            self.email = validated_email.normalized
        except EmailNotValidError as exc:
            raise ValueError("Invalid email address.") from exc

        if not self.password_hash:
            raise ValueError("Password hash cannot be empty.")

        if not isinstance(self.role, UserRole):
            try:
                self.role = UserRole(self.role)
            except ValueError as exc:
                raise ValueError("Invalid user role.") from exc