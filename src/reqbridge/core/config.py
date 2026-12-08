

"""Centralized application configuration."""

import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    """Stores application-wide configuration."""

    app_name: str = "ReqBridge"
    environment: str = "development"
    debug: bool = True
    log_level: str = "INFO"

    jwt_secret_key: str = ""
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    jwt_issuer: str = "reqbridge"
    jwt_audience: str = "reqbridge-users"

    @classmethod
    def from_environment(cls) -> "Settings":
        """Load settings from environment variables."""

        return cls(
            app_name=os.getenv("APP_NAME", "ReqBridge"),
            environment=os.getenv("APP_ENV", "development"),
            debug=os.getenv("DEBUG", "true").lower() == "true",
            log_level=os.getenv("LOG_LEVEL", "INFO").upper(),
            jwt_secret_key=os.getenv("JWT_SECRET_KEY", ""),
            jwt_algorithm=os.getenv("JWT_ALGORITHM", "HS256"),
            access_token_expire_minutes=int(
                os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30")
            ),
            jwt_issuer=os.getenv("JWT_ISSUER", "reqbridge"),
            jwt_audience=os.getenv(
                "JWT_AUDIENCE", "reqbridge-users"
            ),
        )


settings = Settings.from_environment()
