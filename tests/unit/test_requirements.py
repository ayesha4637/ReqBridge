import pytest
from datetime import datetime
from uuid import UUID

from reqbridge.domain.entities.requirement import (
    Requirement,
    RequirementStatus,
)
from reqbridge.domain.entities.requirement_quality import (
    RequirementQualityChecker,
)


def test_requirement_creation():
    requirement = Requirement(
        description="The system shall allow users to log in.",
        language="English",
    )

    assert requirement.description == "The system shall allow users to log in."
    assert requirement.language == "english"
    assert requirement.status == RequirementStatus.PENDING
    assert isinstance(requirement.id, UUID)
    assert isinstance(requirement.created_at, datetime)


def test_requirement_strips_whitespace():
    requirement = Requirement(
        description="  Users can register.  ",
        language="  URDU  ",
    )

    assert requirement.description == "Users can register."
    assert requirement.language == "urdu"


@pytest.mark.parametrize("description", ["", "   "])
def test_empty_requirement_rejected(description):
    with pytest.raises(ValueError, match="cannot be empty"):
        Requirement(description=description, language="english")


@pytest.mark.parametrize("language", ["roman urdu", "french", "arabic", ""])
def test_unsupported_language_rejected(language):
    with pytest.raises(ValueError, match="Language must be English or Urdu"):
        Requirement(description="Users can log in.", language=language)


def test_requirement_quality_detects_vague_word():
    result = RequirementQualityChecker().analyze(
        "The system should be fast."
    )

    assert result.is_vague is True
    assert any("vague words" in issue for issue in result.issues)


def test_requirement_quality_detects_incomplete_text():
    result = RequirementQualityChecker().analyze("Login")

    assert result.is_incomplete is True
    assert any("incomplete" in issue for issue in result.issues)


def test_requirement_quality_detects_duplicate():
    result = RequirementQualityChecker().analyze(
        "The system shall allow users to log in.",
        ["The system shall allow users to log in."],
    )

    assert result.is_duplicate is True
    assert result.is_conflicting is False


def test_requirement_quality_detects_conflict():
    result = RequirementQualityChecker().analyze(
        "The system shall not allow users to log in.",
        ["The system shall allow users to log in."],
    )

    assert result.is_conflicting is True
    assert result.is_duplicate is False


def test_requirement_quality_without_existing_requirements():
    result = RequirementQualityChecker().analyze(
        "The system shall generate a report."
    )

    assert result.is_duplicate is False
    assert result.is_conflicting is False