
from reqbridge.core.config import Settings


def test_default_settings():
    settings = Settings()

    assert settings.app_name == "ReqBridge"
    assert settings.environment == "development"
    assert settings.debug is True
    assert settings.log_level == "INFO"


def test_environment_settings(monkeypatch):
    monkeypatch.setenv("APP_NAME", "ReqBridge Test")
    monkeypatch.setenv("APP_ENV", "testing")
    monkeypatch.setenv("DEBUG", "false")
    monkeypatch.setenv("LOG_LEVEL", "DEBUG")

    settings = Settings.from_environment()

    assert settings.app_name == "ReqBridge Test"
    assert settings.environment == "testing"
    assert settings.debug is False
    assert settings.log_level == "DEBUG"
