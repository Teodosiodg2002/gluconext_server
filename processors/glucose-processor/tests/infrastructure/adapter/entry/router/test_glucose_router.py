from datetime import datetime
from unittest.mock import Mock
from uuid import UUID

import pytest

_GID = UUID("550e8400-e29b-41d4-a716-446655440003")
from fastapi import FastAPI
from fastapi.testclient import TestClient

from application.service.glucose_service import GlucoseService
from domain.model.glucose_record import GlucoseRecord
from infrastructure.adapter.entry.router.glucose_router import create_router


@pytest.fixture
def mock_repo():
    repo = Mock()
    repo.fetch.return_value = [
        GlucoseRecord(
            patient_id="123",
            study_id="456",
            glucose_value=100.0,
            unit="mg/dL",
            measured_at=datetime(2025, 3, 14, 10, 0, 0),
            id=_GID,
        ),
    ]
    return repo


@pytest.fixture
def api_client(mock_repo):
    app = FastAPI()
    service = GlucoseService(mock_repo, Mock())
    app.include_router(create_router(service), prefix="/api")
    return TestClient(app)


def test_post_data(api_client, mock_repo):
    # Arrange
    start = datetime(2025, 1, 1, 0, 0, 0).isoformat()
    end = datetime(2025, 3, 14, 23, 59, 59).isoformat()
    expected = [
        GlucoseRecord(
            patient_id="123",
            study_id="456",
            glucose_value=100.0,
            unit="mg/dL",
            measured_at=datetime(2025, 3, 14, 10, 0, 0),
            id=_GID,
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
    assert data[0]["glucose_value"] == 100.0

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


def test_post_data_batch_returns_results_in_order(api_client, mock_repo):
    # Arrange
    mock_repo.fetch.side_effect = [
        [
            GlucoseRecord(
                patient_id="123",
                study_id="456",
                glucose_value=100.0,
                unit="mg/dL",
                measured_at=datetime(2025, 3, 14, 10, 0, 0),
                id=_GID,
            ),
        ],
        [],
    ]
    start = datetime(2025, 1, 1, 0, 0, 0).isoformat()
    end = datetime(2025, 3, 14, 23, 59, 59).isoformat()

    # Act
    response = api_client.post(
        "/api/data/batch",
        json={
            "queries": [
                {
                    "patientId": "123",
                    "studyId": "456",
                    "startDate": start,
                    "endDate": end,
                },
                {
                    "patientId": "789",
                    "studyId": "456",
                    "startDate": start,
                    "endDate": end,
                },
            ]
        },
    )

    # Assert
    assert response.status_code == 200
    data = response.json()
    assert len(data["results"]) == 2
    assert len(data["results"][0]) == 1
    assert data["results"][0][0]["patient_id"] == "123"
    assert data["results"][1] == []
    assert mock_repo.fetch.call_count == 2