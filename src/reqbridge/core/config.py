
"""Centralized application configuration."""

import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    """Stores application-wide settings."""

    app_name: str = "ReqBridge"
    environment: str = "development"
    debug: bool = True
    log_level: str = "INFO"

    @classmethod
    def from_environment(cls) -> "Settings":
        """Load settings from environment variables."""

        return cls(
            app_name=os.getenv("APP_NAME", "ReqBridge"),
            environment=os.getenv("APP_ENV", "development"),
            debug=os.getenv("DEBUG", "true").lower() == "true",
            log_level=os.getenv("LOG_LEVEL", "INFO").upper(),
        )


settings = Settings.from_environment()

