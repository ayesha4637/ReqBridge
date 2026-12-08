
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

from reqbridge.presentation.api.main import app
from reqbridge.presentation.api.dependencies import get_current_user


@pytest.fixture
def client():
    app.dependency_overrides[get_current_user] = lambda: {
        "id": "test-user-123",
        "full_name": "Test User",
        "email": "test@example.com",
        "role": "administrator",
        "is_active": True,
    }

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


@patch("reqbridge.presentation.api.main.repository")
def test_api_endpoints(mock_repository, client):
    mock_repository.get_all.return_value = []
    mock_repository.get_by_id.return_value = None

    response = client.get("/")
    assert response.status_code == 200

    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

    response = client.get("/requirements")
    assert response.status_code == 200
    assert response.json() == []

    response = client.get("/requirements/unknown-id")
    assert response.status_code == 404


def test_requirement_input_validation(client):
    response = client.post(
        "/requirements",
        json={
            "description": "",
            "language": "english",
        },
    )

    assert response.status_code == 400
    assert response.json()["detail"] == (
        "Requirement description cannot be empty."
    )
