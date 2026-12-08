
from unittest.mock import MagicMock

import pytest

from reqbridge.domain.entities.meeting import Meeting, MeetingStatus
from reqbridge.infrastructure.database import meeting_repository


@pytest.fixture
def repository(monkeypatch):
    mock_collection = MagicMock()
    mock_database = {"meetings": mock_collection}

    monkeypatch.setattr(
        meeting_repository,
        "connect_to_mongodb",
        lambda: mock_database,
    )

    repo = meeting_repository.MeetingRepository()
    return repo, mock_collection


def create_meeting():
    return Meeting(
        project_id="P1",
        uploaded_by="U1",
        filename="meeting.wav",
    )


def test_create_meeting(repository):
    repo, collection = repository
    meeting = create_meeting()

    result = repo.create(meeting)

    assert result == meeting.id
    collection.insert_one.assert_called_once()

    document = collection.insert_one.call_args[0][0]
    assert document["_id"] == meeting.id
    assert document["project_id"] == "P1"
    assert document["filename"] == "meeting.wav"
    assert document["status"] == MeetingStatus.UPLOADED.value


def test_get_by_id(repository):
    repo, collection = repository
    expected = {"project_id": "P1", "filename": "meeting.wav"}
    collection.find_one.return_value = expected

    result = repo.get_by_id("M1")

    assert result == expected
    collection.find_one.assert_called_once_with(
        {"_id": "M1"},
        {"_id": 0},
    )


def test_get_by_project(repository):
    repo, collection = repository
    expected = [{"filename": "meeting.wav"}]
    collection.find.return_value = expected

    result = repo.get_by_project("P1")

    assert result == expected
    collection.find.assert_called_once_with(
        {"project_id": "P1"},
        {"_id": 0},
    )


def test_update_transcript(repository):
    repo, collection = repository
    collection.update_one.return_value.matched_count = 1

    result = repo.update_transcript("M1", "Meeting transcript", "en")

    assert result is True

    update = collection.update_one.call_args[0][1]["$set"]
    assert update["transcript"] == "Meeting transcript"
    assert update["language"] == "en"
    assert update["status"] == MeetingStatus.TRANSCRIBED.value
    assert "updated_at" in update


def test_update_status(repository):
    repo, collection = repository
    collection.update_one.return_value.matched_count = 1

    result = repo.update_status("M1", MeetingStatus.REVIEWED)

    assert result is True

    update = collection.update_one.call_args[0][1]["$set"]
    assert update["status"] == MeetingStatus.REVIEWED.value
    assert "updated_at" in update


def test_delete_meeting(repository):
    repo, collection = repository
    collection.delete_one.return_value.deleted_count = 1

    result = repo.delete("M1")

    assert result is True
    collection.delete_one.assert_called_once_with({"_id": "M1"})


def test_update_returns_false_when_meeting_does_not_exist(repository):
    repo, collection = repository
    collection.update_one.return_value.matched_count = 0

    result = repo.update_status("MISSING", MeetingStatus.REVIEWED)

    assert result is False


def test_delete_returns_false_when_meeting_does_not_exist(repository):
    repo, collection = repository
    collection.delete_one.return_value.deleted_count = 0

    result = repo.delete("MISSING")

    assert result is False
