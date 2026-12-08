
import pytest

from reqbridge.domain.entities.user import User, UserRole


def test_user_creation():
    user = User(
        full_name="Ayesha Sadiqa",
        email="AYESHA@example.com",
        password_hash="test_hash",
    )

    assert user.full_name == "Ayesha Sadiqa"
    assert user.email == "ayesha@example.com"
    assert user.password_hash == "test_hash"
    assert user.role == UserRole.CLIENT
    assert user.is_active is True
    assert user.id is not None
    assert user.created_at is not None


def test_user_strips_whitespace():
    user = User(
        full_name="  Ayesha  ",
        email="  AYESHA@example.com ",
        password_hash="test_hash",
    )

    assert user.full_name == "Ayesha"
    assert user.email == "ayesha@example.com"


def test_empty_name_rejected():
    with pytest.raises(ValueError):
        User(
            full_name=" ",
            email="test@example.com",
            password_hash="test_hash",
        )


def test_empty_email_rejected():
    with pytest.raises(ValueError):
        User(
            full_name="Test User",
            email=" ",
            password_hash="test_hash",
        )


def test_empty_password_hash_rejected():
    with pytest.raises(ValueError):
        User(
            full_name="Test User",
            email="test@example.com",
            password_hash="",
        )


def test_invalid_role_rejected():
    with pytest.raises(ValueError):
        User(
            full_name="Test User",
            email="test@example.com",
            password_hash="test_hash",
            role="admin",
        )


def test_all_roles_exist():
    assert UserRole.ADMINISTRATOR.value == "administrator"
    assert UserRole.BUSINESS_ANALYST.value == "business_analyst"
    assert UserRole.CLIENT.value == "client"


def test_user_accepts_string_role():
    user = User(
        full_name="Test User",
        email="test@example.com",
        password_hash="test_hash",
        role="administrator",
    )

    assert user.role == UserRole.ADMINISTRATOR
