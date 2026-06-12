from datetime import datetime
from unittest.mock import Mock
from uuid import UUID

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from application.service.analytics_service import AnalyticsService
from domain.model.analytic_record import AnalyticRecord
from infrastructure.adapter.entry.router.analytics_router import create_router


@pytest.fixture
def mock_data_source():
    return Mock()


@pytest.fixture
def mock_analytics_repo():
    repo = Mock()
    repo.fetch.return_value = [
        AnalyticRecord(
            "456",
            "123",
            120.0,
            datetime(2025, 3, 14, 10, 0, 0),
            id=UUID("550e8400-e29b-41d4-a716-446655440002"),
        ),
    ]
    return repo


@pytest.fixture
def mock_publisher():
    return Mock()


@pytest.fixture
def api_client(mock_data_source, mock_analytics_repo, mock_publisher):
    app = FastAPI()
    service = AnalyticsService(mock_data_source, mock_analytics_repo, mock_publisher)
    app.include_router(create_router(service), prefix="/api")
    return TestClient(app)


def test_post_analytics(api_client):
    # Arrange
    # Act
    response = api_client.post(
        "/api/analytics-queries",
        json={
            "patientId": "123",
            "studyId": "456",
            "startDate": "2025-01-01T00:00:00",
            "endDate": "2025-03-14T23:59:59",
        },
    )

    # Assert
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["patient_id"] == "123"
    assert data[0]["predicted_value"] == 120.0


def test_post_analytics_returns_empty_list_when_not_found(api_client, mock_analytics_repo):
    # Arrange
    mock_analytics_repo.fetch.return_value = []

    # Act
    response = api_client.post(
        "/api/analytics-queries",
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
