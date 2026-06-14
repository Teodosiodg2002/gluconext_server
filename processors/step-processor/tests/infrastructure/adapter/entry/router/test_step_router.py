from datetime import datetime
from unittest.mock import Mock
from uuid import UUID

import pytest

_SID = UUID("550e8400-e29b-41d4-a716-446655440012")
from fastapi import FastAPI
from fastapi.testclient import TestClient

from application.service.step_service import StepService
from domain.model.step_record import StepRecord
from infrastructure.adapter.entry.router.step_router import create_router


@pytest.fixture
def mock_repo():
    repo = Mock()
    repo.fetch.return_value = [
        StepRecord(
            patient_id="123",
            study_id="456",
            step_count=3000,
            unit="count",
            measured_at=datetime(2025, 3, 14, 10, 0, 0),
            id=_SID,
        ),
    ]
    return repo


@pytest.fixture
def api_client(mock_repo):
    app = FastAPI()
    service = StepService(mock_repo, Mock())
    app.include_router(create_router(service), prefix="/api")
    return TestClient(app)


def test_post_data(api_client, mock_repo):
    # Arrange
    start = datetime(2025, 1, 1, 0, 0, 0).isoformat()
    end = datetime(2025, 3, 14, 23, 59, 59).isoformat()
    expected = [
        StepRecord(
            patient_id="123",
            study_id="456",
            step_count=3000,
            unit="count",
            measured_at=datetime(2025, 3, 14, 10, 0, 0),
            id=_SID,
        ),
    ]
    mock_repo.fetch.return_value = expected
    # Act
    response = api_client.post(
        "/api/data",
        json={
            "patientId": "123",
            "studyId": "456",
            "startDate": start,
            "endDate": end,
        },
    )

    # Assert
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["patient_id"] == "123"
    assert data[0]["step_count"] == 3000
    assert data[0]["unit"] == "count"
    assert data[0]["data_type"] == "step"


def test_post_data_returns_empty_list_when_not_found(api_client, mock_repo):
    # Arrange
    mock_repo.fetch.return_value = []

    # Act
    response = api_client.post(
        "/api/data",
        json={
            "patientId": "123",
            "studyId": "456",
            "startDate": "2025-01-01T00:00:00",
            "endDate": "2025-03-14T23:59:59",
        },
    )

    # Assert
    assert response.status_code == 200
    assert response.json() == []
