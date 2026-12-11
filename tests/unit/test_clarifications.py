
from unittest.mock import MagicMock, patch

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


def make_quality(
    vague=False,
    incomplete=False,
    duplicate=False,
    conflicting=False,
):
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
    service.clarification_repository.get_by_requirement.return_value = []

    ai_response = """
    {
        "questions": [
            "What response time is expected?",
            "Which operations require high performance?"
        ]
    }
    """

    with patch(
        "reqbridge.application.services.clarification_service.GroqAIClient"
    ) as mock_ai:
        mock_ai.return_value.generate.return_value = ai_response

        result = service.generate_questions("REQ-1")

    assert len(result) == 2
    assert all(item["status"] == "pending" for item in result)
    assert all(item["requirement_id"] == "REQ-1" for item in result)
    assert service.clarification_repository.save.call_count == 2


def test_generate_questions_requirement_not_found(service):
    service.requirement_repository.get_by_id.return_value = None

    result = service.generate_questions("INVALID")

    assert result is None


def test_generate_questions_avoids_duplicates(service):
    existing_question = "What response time is expected?"

    service.requirement_repository.get_by_id.return_value = {
        "description": "The system should be fast."
    }
    service.requirement_repository.get_descriptions_except.return_value = []
    service.clarification_repository.get_by_requirement.return_value = [
        {"question": existing_question, "answer": None}
    ]

    ai_response = """
    {
        "questions": [
            "What response time is expected?"
        ]
    }
    """

    with patch(
        "reqbridge.application.services.clarification_service.GroqAIClient"
    ) as mock_ai:
        mock_ai.return_value.generate.return_value = ai_response

        result = service.generate_questions("REQ-1")

    assert result == []
    service.clarification_repository.save.assert_not_called()


def test_generate_questions_handles_answered_context(service):
    service.requirement_repository.get_by_id.return_value = {
        "description": "Users can log in."
    }
    service.requirement_repository.get_descriptions_except.return_value = []
    service.clarification_repository.get_by_requirement.return_value = [
        {
            "question": "Which login method?",
            "answer": "Email and password",
        }
    ]

    ai_response = '{"questions": ["Is two-factor authentication required?"]}'

    with patch(
        "reqbridge.application.services.clarification_service.GroqAIClient"
    ) as mock_ai:
        mock_ai.return_value.generate.return_value = ai_response

        result = service.generate_questions("REQ-1")

    assert len(result) == 1
    assert result[0]["question"] == (
        "Is two-factor authentication required?"
    )


def test_generate_questions_invalid_ai_response_uses_fallback(service):
    service.requirement_repository.get_by_id.return_value = {
        "description": "The system should be fast."
    }
    service.requirement_repository.get_descriptions_except.return_value = []
    service.clarification_repository.get_by_requirement.return_value = []
    service.quality_checker.analyze.return_value = make_quality(vague=True)

    with patch(
        "reqbridge.application.services.clarification_service.GroqAIClient"
    ) as mock_ai:
        mock_ai.return_value.generate.return_value = "Invalid JSON"

        result = service.generate_questions("REQ-1")

    assert len(result) == 1
    assert result[0]["status"] == "pending"
    assert result[0]["requirement_id"] == "REQ-1"
    assert "clarify" in result[0]["question"].lower()
    service.quality_checker.analyze.assert_called_once()
    service.clarification_repository.save.assert_called_once()


def test_issue_count_uses_boolean_quality_flags(service):
    quality = make_quality(
        vague=True,
        incomplete=True,
        duplicate=True,
    )

    assert service._get_issue_count(quality) == 3


def test_issue_count_returns_zero_without_detected_issues(service):
    quality = make_quality()

    assert service._get_issue_count(quality) == 0


def test_fallback_generates_urdu_questions(service):
    quality = make_quality(vague=True)

    questions = service._create_fallback_questions(
        quality_analysis=quality,
        limit=2,
        language="Urdu",
    )

    assert len(questions) == 1
    assert "وضاحت" in questions[0]


def test_generate_questions_does_not_repeat_answered_questions(service):
    service.requirement_repository.get_by_id.return_value = {
        "description": "The system should be fast."
    }
    service.requirement_repository.get_descriptions_except.return_value = []
    service.clarification_repository.get_by_requirement.return_value = [
        {
            "question": "What response time is expected?",
            "answer": "Two seconds",
            "status": "answered",
        }
    ]

    ai_response = """
    {
        "questions": [
            "What response time is expected?",
            "Which operations require high performance?"
        ]
    }
    """

    with patch(
        "reqbridge.application.services.clarification_service.GroqAIClient"
    ) as mock_ai:
        mock_ai.return_value.generate.return_value = ai_response

        result = service.generate_questions("REQ-1")

    assert len(result) == 1
    assert result[0]["question"] == (
        "Which operations require high performance?"
    )


def test_generate_questions_does_not_generate_while_pending(service):
    service.requirement_repository.get_by_id.return_value = {
        "description": "The system should be fast."
    }
    service.requirement_repository.get_descriptions_except.return_value = []
    service.clarification_repository.get_by_requirement.return_value = [
        {
            "question": "What response time is expected?",
            "answer": None,
            "status": "pending",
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
            "answer": "Email and password",
        }
    ]
    service.requirement_repository.get_descriptions_except.return_value = []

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

def test_verify_answer(service):
    service.clarification_repository.get_by_id.return_value = {
        "clarification_id": "CL-1",
        "status": "answered",
    }
    service.clarification_repository.verify_answer.return_value = True

    result = service.verify_answer("CL-1", "ADMIN-1")

    assert result is True
    service.clarification_repository.verify_answer.assert_called_once_with(
        "CL-1",
        "ADMIN-1",
    )


def test_verify_answer_not_found(service):
    service.clarification_repository.get_by_id.return_value = None

    assert service.verify_answer("CL-1", "ADMIN-1") is False


def test_verify_answer_not_answered(service):
    service.clarification_repository.get_by_id.return_value = {
        "clarification_id": "CL-1",
        "status": "pending",
    }

    assert service.verify_answer("CL-1", "ADMIN-1") is False


def test_verify_answer_empty_admin_id(service):
    with pytest.raises(ValueError, match="Administrator ID"):
        service.verify_answer("CL-1", "  ")
