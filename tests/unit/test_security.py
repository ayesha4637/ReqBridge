
import pytest

from reqbridge.infrastructure.security.password_hasher import (
    hash_password,
    verify_password,
)
from reqbridge.infrastructure.security.token_service import (
    create_access_token,
    decode_access_token,
)


SECRET = "test-secret-key-for-unit-testing-only"


def test_password_hashing():
    hashed = hash_password("StrongPassword123!")

    assert hashed != "StrongPassword123!"
    assert verify_password("StrongPassword123!", hashed)


def test_wrong_password_rejected():
    hashed = hash_password("StrongPassword123!")

    assert not verify_password("WrongPassword123!", hashed)


def test_empty_password_rejected():
    with pytest.raises(ValueError):
        hash_password("")


def test_token_creation():
    token = create_access_token(
        user_id="user-123",
        role="client",
        secret_key=SECRET,
    )

    assert isinstance(token, str)


def test_token_decoding():
    token = create_access_token(
        user_id="user-123",
        role="client",
        secret_key=SECRET,
    )

    payload = decode_access_token(token, SECRET)

    assert payload["sub"] == "user-123"
    assert payload["role"] == "client"


def test_invalid_token_rejected():
    result = decode_access_token("invalid.token.value", SECRET)

    assert result is None


def test_wrong_secret_rejected():
    token = create_access_token(
        user_id="user-123",
        role="client",
        secret_key=SECRET,
    )

    result = decode_access_token(token, "wrong-secret")

    assert result is None
