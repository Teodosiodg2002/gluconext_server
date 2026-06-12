from datetime import datetime, timezone
from unittest.mock import patch
from uuid import UUID

import pytest
from fastapi.testclient import TestClient

from domain.model.recommendation_record import RecommendationRecord
from infrastructure.adapter.out.persistence.recommendation_sqlalchemy_repository import (
    RecommendationSqlAlchemyRepository,
)

pytestmark = pytest.mark.integration

_STUDY_ID = UUID("cccccccc-cccc-cccc-cccc-cccccccccccc")
_PATIENT_ID = UUID("bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb")


@pytest.fixture
def api_client():
    with (
        patch("app_factory.threading.Thread"),
        patch("app_factory.run_recommendation_scheduler"),
    ):
        from app_factory import build_app

        with TestClient(build_app()) as client:
            yield client


def test_post_recommendations_returns_empty_when_table_is_empty(api_client):
    # Act
    response = api_client.post(
        "/api/recommendations-queries",
        json={
            "studyId": str(_STUDY_ID),
            "patientId": str(_PATIENT_ID),
            "startDate": "2020-01-01T00:00:00",
            "endDate": "2030-12-31T23:59:59",
        },
    )

    # Assert
    assert response.status_code == 200
    assert response.json() == {"recommendations": []}


def test_post_recommendation_latest_returns_row_persisted_in_postgres(api_client):
    # Arrange
    RecommendationSqlAlchemyRepository().save(
        RecommendationRecord(
            _STUDY_ID,
            _PATIENT_ID,
            None,
            120.0,
            "Glucosa en rango objetivo. Mantener hábitos actuales.",
            datetime.now(timezone.utc),
        )
    )

    # Act
    response = api_client.post(
        "/api/recommendations-queries/latest",
        json={"studyId": str(_STUDY_ID), "patientId": str(_PATIENT_ID)},
    )

    # Assert
    assert response.status_code == 200
    data = response.json()
    assert len(data["recommendations"]) == 1
    assert data["recommendations"][0]["patient_id"] == str(_PATIENT_ID)
    assert data["recommendations"][0]["study_id"] == str(_STUDY_ID)
    assert (
        data["recommendations"][0]["recommendation_text"]
        == "Glucosa en rango objetivo. Mantener hábitos actuales."
    )
