from datetime import datetime, timezone
from unittest.mock import Mock
from uuid import UUID

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from application.service.recommendation_service import RecommendationService
from domain.model.criteria import Criteria
from domain.model.recommendation_record import RecommendationRecord
from infrastructure.adapter.entry.router.recommendation_router import create_router

_SID = UUID("550e8400-e29b-41d4-a716-446655440060")
_PID = UUID("550e8400-e29b-41d4-a716-446655440061")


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
    # Arrange
    rid = UUID("550e8400-e29b-41d4-a716-446655440040")
    aid = UUID("550e8400-e29b-41d4-a716-446655440041")
    record = RecommendationRecord(
        _SID,
        _PID,
        aid,
        120.0,
        "Glucosa en rango objetivo. Mantener hábitos actuales.",
        datetime.now(timezone.utc),
        id=rid,
    )
    mock_repo.find_latest.return_value = record

    # Act
    response = api_client.post(
        "/api/recommendations-queries/latest",
        json={"studyId": str(_SID), "patientId": str(_PID)},
    )

    # Assert
    assert response.status_code == 200
    data = response.json()
    assert data["recommendations"][0]["patient_id"] == str(_PID)
    assert data["recommendations"][0]["study_id"] == str(_SID)
    assert (
        data["recommendations"][0]["recommendation_text"]
        == "Glucosa en rango objetivo. Mantener hábitos actuales."
    )
    mock_repo.find_latest.assert_called_once()
    crit = mock_repo.find_latest.call_args[0][0]
    assert isinstance(crit, Criteria)
    assert crit.study_id == str(_SID)
    assert crit.patient_id == str(_PID)


def test_post_recommendation_latest_returns_empty_when_not_found(api_client, mock_repo):
    # Arrange
    mock_repo.find_latest.return_value = None

    # Act
    response = api_client.post(
        "/api/recommendations-queries/latest",
        json={"studyId": str(_SID), "patientId": str(_PID)},
    )

    # Assert
    assert response.status_code == 200
    assert response.json() == {"recommendations": []}


def test_post_recommendations_returns_records(api_client, mock_repo):
    # Arrange
    now = datetime.now(timezone.utc)
    records = [
        RecommendationRecord(
            _SID,
            _PID,
            UUID("550e8400-e29b-41d4-a716-446655440041"),
            65.0,
            "Glucosa baja. Considere tomar un snack o glucosa.",
            now,
            id=UUID("550e8400-e29b-41d4-a716-446655440040"),
        ),
        RecommendationRecord(
            _SID,
            _PID,
            UUID("550e8400-e29b-41d4-a716-446655440043"),
            200.0,
            "Glucosa alta. Considere actividad ligera o ajuste de insulina según indicación médica.",
            now,
            id=UUID("550e8400-e29b-41d4-a716-446655440042"),
        ),
    ]
    mock_repo.fetch.return_value = records

    # Act
    response = api_client.post(
        "/api/recommendations-queries",
        json={
            "studyId": str(_SID),
            "patientId": str(_PID),
            "startDate": "2025-01-01T00:00:00",
            "endDate": "2025-12-31T23:59:59",
        },
    )

    # Assert
    assert response.status_code == 200
    data = response.json()
    assert len(data["recommendations"]) == 2
    assert data["recommendations"][0]["predicted_value"] == 65.0
    assert data["recommendations"][1]["predicted_value"] == 200.0
    mock_repo.fetch.assert_called_once()
    crit = mock_repo.fetch.call_args[0][0]
    assert isinstance(crit, Criteria)
    assert crit.study_id == str(_SID)
    assert crit.patient_id == str(_PID)


def test_post_recommendations_returns_empty_when_not_found(api_client, mock_repo):
    # Arrange
    mock_repo.fetch.return_value = []

    # Act
    response = api_client.post(
        "/api/recommendations-queries",
        json={
            "studyId": str(_SID),
            "patientId": str(_PID),
            "startDate": "2025-01-01T00:00:00",
            "endDate": "2025-12-31T23:59:59",
        },
    )

    # Assert
    assert response.status_code == 200
    assert response.json() == {"recommendations": []}
