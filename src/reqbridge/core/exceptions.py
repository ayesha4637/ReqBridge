
"""Custom exceptions for ReqBridge."""


class ReqBridgeException(Exception):
    """Base exception for the ReqBridge application."""


class ConfigurationError(ReqBridgeException):
    """Raised when application configuration is invalid."""


class AIServiceError(ReqBridgeException):
    """Raised when an AI service encounters an error."""


class AudioProcessingError(ReqBridgeException):
    """Raised when audio processing fails."""


class RequirementValidationError(ReqBridgeException):
    """Raised when a requirement fails validation."""


class DocumentGenerationError(ReqBridgeException):
    """Raised when SRS document generation fails."""
