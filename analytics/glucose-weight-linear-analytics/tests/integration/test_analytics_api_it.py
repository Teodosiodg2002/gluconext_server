from datetime import datetime
from unittest.mock import Mock, patch

import pytest
from fastapi.testclient import TestClient

from domain.model.analytic_record import AnalyticRecord
from infrastructure.adapter.out.persistence.analytics_sqlalchemy_repository import (
    AnalyticsSqlAlchemyRepository,
)

pytestmark = pytest.mark.integration


@pytest.fixture
def api_client():
    with (
        patch("app_factory.threading.Thread"),
        patch("app_factory.run_analytics_scheduler"),
        patch("app_factory.RabbitChannelProvider"),
        patch("app_factory.RabbitAnalyticEventPublisherService") as publisher_cls,
        patch("app_factory.DataSourceHttpRepository") as data_source_cls,
    ):
        publisher_cls.return_value = Mock()
        data_source_cls.return_value = Mock()
        from app_factory import build_app

        with TestClient(build_app()) as client:
            yield client


def test_post_analytics_returns_empty_when_table_is_empty(api_client):
    # Act
    response = api_client.post(
        "/api/analytics-queries",
        json={
            "patientId": "patient-1",
            "studyId": "study-1",
            "startDate": "2020-01-01T00:00:00",
            "endDate": "2030-12-31T23:59:59",
        },
    )

    # Assert
    assert response.status_code == 200
    assert response.json() == []


def test_post_analytics_returns_rows_persisted_in_postgres(api_client):
    # Arrange
    predicted_at = datetime(2025, 3, 14, 10, 0, 0)
    AnalyticsSqlAlchemyRepository().save(
        AnalyticRecord(
            study_id="study-1",
            patient_id="patient-1",
            predicted_value=98.5,
            predicted_at=predicted_at,
        )
    )

    # Act
    response = api_client.post(
        "/api/analytics-queries",
        json={
            "patientId": "patient-1",
            "studyId": "study-1",
            "startDate": "2020-01-01T00:00:00",
            "endDate": "2030-12-31T23:59:59",
        },
    )

    # Assert
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["patient_id"] == "patient-1"
    assert data[0]["predicted_value"] == 98.5
    assert data[0]["analytics_type"] == "glucose_weight_linear"
