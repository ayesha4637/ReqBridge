
from unittest.mock import MagicMock

import pytest

from reqbridge.application.services.authentication_service import (
    AuthenticationService,
)
from reqbridge.domain.entities.user import UserRole
from reqbridge.infrastructure.security.password_hasher import (
    hash_password,
)


@pytest.fixture
def repository():
    return MagicMock()


@pytest.fixture
def service(repository):
    return AuthenticationService(repository=repository)


def test_register_user(service, repository):
    result = service.register_user(
        full_name="Ayesha Sadiqa",
        email="ayesha@example.com",
        password="StrongPassword123!",
    )

    assert result["email"] == "ayesha@example.com"
    assert result["role"] == "client"
    repository.create.assert_called_once()


def test_register_rejects_short_password(service):
    with pytest.raises(ValueError):
        service.register_user(
            "Test User",
            "test@example.com",
            "123",
        )


def test_login_success(service, repository):
    repository.get_by_email.return_value = {
        "_id": "user-123",
        "password_hash": hash_password("StrongPassword123!"),
        "role": "client",
        "is_active": True,
    }

    result = service.login(
        "test@example.com",
        "StrongPassword123!",
    )

    assert "access_token" in result
    assert result["token_type"] == "bearer"


def test_login_wrong_password(service, repository):
    repository.get_by_email.return_value = {
        "_id": "user-123",
        "password_hash": hash_password("StrongPassword123!"),
        "role": "client",
        "is_active": True,
    }

    with pytest.raises(ValueError):
        service.login(
            "test@example.com",
            "WrongPassword123!",
        )


def test_login_user_not_found(service, repository):
    repository.get_by_email.return_value = None

    with pytest.raises(ValueError):
        service.login(
            "missing@example.com",
            "StrongPassword123!",
        )


def test_login_inactive_user(service, repository):
    repository.get_by_email.return_value = {
        "_id": "user-123",
        "password_hash": hash_password("StrongPassword123!"),
        "role": "client",
        "is_active": False,
    }

    with pytest.raises(ValueError):
        service.login(
            "test@example.com",
            "StrongPassword123!",
        )
