
from unittest.mock import MagicMock

import pytest

from reqbridge.application.services.clarification_service import (
    ClarificationService,
)
from reqbridge.domain.entities.requirement_quality import RequirementQuality


@pytest.fixture
def service():
    obj = ClarificationService.__new__(ClarificationService)
    obj.clarification_repository = MagicMock()
    obj.requirement_repository = MagicMock()
    obj.quality_checker = MagicMock()
    return obj


def make_quality(vague=False, incomplete=False,
                 duplicate=False, conflicting=False):
    return RequirementQuality(
        is_vague=vague,
        is_incomplete=incomplete,
        is_duplicate=duplicate,
        is_conflicting=conflicting,
        issues=[],
    )


def test_generate_questions_for_vague_requirement(service):
    service.requirement_repository.get_by_id.return_value = {
        "description": "The system should be fast."
    }
    service.requirement_repository.get_descriptions_except.return_value = []
    service.quality_checker.analyze.return_value = make_quality(vague=True)
    service.clarification_repository.get_by_requirement.return_value = []

    result = service.generate_questions("REQ-1")

    assert len(result) == 1
    assert result[0]["status"] == "pending"
    assert result[0]["requirement_id"] == "REQ-1"
    service.clarification_repository.save.assert_called_once()


def test_generate_questions_requirement_not_found(service):
    service.requirement_repository.get_by_id.return_value = None

    result = service.generate_questions("INVALID")

    assert result is None


def test_generate_questions_avoids_duplicates(service):
    service.requirement_repository.get_by_id.return_value = {
        "description": "The system should be fast."
    }
    service.requirement_repository.get_descriptions_except.return_value = []
    service.quality_checker.analyze.return_value = make_quality(vague=True)
    service.clarification_repository.get_by_requirement.return_value = [
        {
            "question": "Can you provide more specific details about this requirement?"
        }
    ]

    result = service.generate_questions("REQ-1")

    assert result == []
    service.clarification_repository.save.assert_not_called()


def test_get_questions(service):
    service.requirement_repository.get_by_id.return_value = {
        "description": "Users can log in."
    }
    expected = [{"question": "Explain login behavior"}]
    service.clarification_repository.get_by_requirement.return_value = expected

    assert service.get_questions("REQ-1") == expected


def test_get_questions_requirement_not_found(service):
    service.requirement_repository.get_by_id.return_value = None

    assert service.get_questions("INVALID") is None


def test_get_pending_questions(service):
    service.requirement_repository.get_by_id.return_value = {
        "description": "Users can log in."
    }
    expected = [{"status": "pending"}]
    service.clarification_repository.get_pending.return_value = expected

    assert service.get_pending_questions("REQ-1") == expected


def test_submit_empty_answer(service):
    with pytest.raises(ValueError, match="Answer cannot be empty"):
        service.submit_answer("CL-1", "   ")


def test_submit_answer_not_found(service):
    service.clarification_repository.get_by_id.return_value = None

    assert service.submit_answer("INVALID", "Login using email") is None


def test_submit_answer_other_questions_pending(service):
    service.clarification_repository.get_by_id.return_value = {
        "requirement_id": "REQ-1"
    }
    service.clarification_repository.submit_answer.return_value = True
    service.clarification_repository.get_pending.return_value = [
        {"question": "Another question"}
    ]

    result = service.submit_answer("CL-1", "Use email")

    assert result["clarification_completed"] is False
    assert result["pending_questions"] == 1


def test_submit_answer_all_questions_completed(service):
    service.clarification_repository.get_by_id.return_value = {
        "requirement_id": "REQ-1"
    }
    service.clarification_repository.submit_answer.return_value = True
    service.clarification_repository.get_pending.return_value = []
    service.requirement_repository.get_by_id.return_value = {
        "description": "Users can log in."
    }
    service.clarification_repository.get_by_requirement.return_value = [
        {
            "question": "Which login method?",
            "answer": "Email and password"
        }
    ]
    service.requirement_repository.get_descriptions_except.return_value = []
    service.quality_checker.analyze.return_value = make_quality()

    result = service.submit_answer("CL-1", "Email and password")

    assert result["clarification_completed"] is True
    assert "Email and password" in result["clarified_description"]
    service.requirement_repository.save_clarification_result.assert_called_once()


def test_submit_answer_save_failure(service):
    service.clarification_repository.get_by_id.return_value = {
        "requirement_id": "REQ-1"
    }
    service.clarification_repository.submit_answer.return_value = False

    assert service.submit_answer("CL-1", "Email") is None


def test_submit_answer_requirement_missing_after_completion(service):
    service.clarification_repository.get_by_id.return_value = {
        "requirement_id": "REQ-1"
    }
    service.clarification_repository.submit_answer.return_value = True
    service.clarification_repository.get_pending.return_value = []
    service.requirement_repository.get_by_id.return_value = None

    assert service.submit_answer("CL-1", "Email") is None
