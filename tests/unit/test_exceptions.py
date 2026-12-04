
import pytest

from reqbridge.core.exceptions import (
    ReqBridgeException,
    AIServiceError,
    AudioProcessingError,
    RequirementValidationError,
    DocumentGenerationError,
)


@pytest.mark.parametrize(
    "exception_class",
    [
        AIServiceError,
        AudioProcessingError,
        RequirementValidationError,
        DocumentGenerationError,
    ],
)
def test_custom_exceptions(exception_class):
    error = exception_class("Test error")

    assert isinstance(error, ReqBridgeException)
    assert str(error) == "Test error"
