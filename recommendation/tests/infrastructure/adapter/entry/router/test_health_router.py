from datetime import datetime, timezone
from unittest.mock import Mock
from uuid import UUID

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from application.service.recommendation_service import RecommendationService
from domain.model.recommendation_record import RecommendationRecord
from infrastructure.adapter.entry.router.recommendation_router import create_router


@pytest.fixture
def mock_repo():
    return Mock()


@pytest.fixture
def api_client(mock_repo):
    app = FastAPI()
    service = RecommendationService(mock_repo)
    app.include_router(create_router(service), prefix="/api")
    return TestClient(app)


def test_post_recommendation_latest_returns_record(api_client, mock_repo):
    rid = UUID("550e8400-e29b-41d4-a716-446655440040")
    aid = UUID("550e8400-e29b-41d4-a716-446655440041")
    record = RecommendationRecord(
        "456",
        "123",
        aid,
        120.0,
        "Glucosa en rango objetivo. Mantener hábitos actuales.",
        datetime.now(timezone.utc),
        id=rid,
    )
    mock_repo.find_latest.return_value = record

    response = api_client.post(
        "/api/recommendations-queries/latest",
        json={"studyId": "456", "patientId": "123"},
    )

    assert response.status_code == 200
    data = response.json()
    assert data["patient_id"] == "123"
    assert data["study_id"] == "456"
    assert data["recommendation_text"] == "Glucosa en rango objetivo. Mantener hábitos actuales."
    mock_repo.find_latest.assert_called_once_with("456", "123")


def test_post_recommendation_latest_returns_404_when_not_found(api_client, mock_repo):
    mock_repo.find_latest.return_value = None

    response = api_client.post(
        "/api/recommendations-queries/latest",
        json={"studyId": "456", "patientId": "123"},
    )

    assert response.status_code == 404
    assert "detail" in response.json()
