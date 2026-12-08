
"""Secure password hashing utilities using Argon2."""

from pwdlib import PasswordHash


_password_hash = PasswordHash.recommended()


def hash_password(password: str) -> str:
    """Generate a secure Argon2 password hash."""

    if not password or not password.strip():
        raise ValueError("Password cannot be empty.")

    return _password_hash.hash(password)


def verify_password(password: str, hashed_password: str) -> bool:
    """Verify a password against its stored hash."""

    if not password or not hashed_password:
        return False

    try:
        return _password_hash.verify(password, hashed_password)
    except (ValueError, TypeError):
        return False
