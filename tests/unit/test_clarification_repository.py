
from unittest.mock import MagicMock

import pytest

from reqbridge.infrastructure.database import clarification_repository


@pytest.fixture
def repository(monkeypatch):
    mock_collection = MagicMock()
    mock_database = {"clarifications": mock_collection}

    monkeypatch.setattr(
        clarification_repository,
        "connect_to_mongodb",
        lambda: mock_database,
    )

    repo = clarification_repository.ClarificationRepository()
    return repo, mock_collection


def test_verify_answer(repository):
    repo, collection = repository
    collection.update_one.return_value.modified_count = 1

    result = repo.verify_answer("CL-1", "ADMIN-1")

    assert result is True

    query = collection.update_one.call_args[0][0]
    update = collection.update_one.call_args[0][1]["$set"]

    assert query == {
        "clarification_id": "CL-1",
        "status": "answered",
    }

    assert update["status"] == "verified"
    assert update["verified_by"] == "ADMIN-1"
    assert "verified_at" in update


def test_verify_answer_returns_false_when_not_answered(repository):
    repo, collection = repository
    collection.update_one.return_value.modified_count = 0

    result = repo.verify_answer("CL-1", "ADMIN-1")

    assert result is False


def test_verify_answer_returns_false_when_already_verified(repository):
    repo, collection = repository
    collection.update_one.return_value.modified_count = 0

    result = repo.verify_answer("CL-1", "ADMIN-1")

    assert result is False
