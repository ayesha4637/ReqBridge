
"""JWT creation and verification utilities."""

from datetime import datetime, timedelta, timezone

import jwt
from jwt.exceptions import InvalidTokenError

from reqbridge.core.config import settings


def create_access_token(
    user_id: str,
    role: str,
    secret_key: str | None = None,
) -> str:
    """Create a signed JWT access token."""

    key = secret_key or settings.jwt_secret_key

    if not key or len(key.encode("utf-8")) < 32:
        raise ValueError(
            "JWT secret key must contain at least 32 bytes."
        )

    now = datetime.now(timezone.utc)

    payload = {
        "sub": user_id,
        "role": role,
        "iat": now,
        "exp": now + timedelta(
            minutes=settings.access_token_expire_minutes
        ),
        "iss": settings.jwt_issuer,
        "aud": settings.jwt_audience,
    }

    return jwt.encode(
        payload,
        key,
        algorithm=settings.jwt_algorithm,
    )


def decode_access_token(
    token: str,
    secret_key: str | None = None,
) -> dict | None:
    """Verify and decode a JWT access token."""

    key = secret_key or settings.jwt_secret_key

    if not token or not key or len(key.encode("utf-8")) < 32:
        return None

    try:
        return jwt.decode(
            token,
            key,
            algorithms=[settings.jwt_algorithm],
            issuer=settings.jwt_issuer,
            audience=settings.jwt_audience,
            options={
                "require": ["exp", "sub", "iat", "iss", "aud"],
            },
        )

    except InvalidTokenError:
        return None
