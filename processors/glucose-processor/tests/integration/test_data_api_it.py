from datetime import datetime
from unittest.mock import Mock, patch

import pytest
from fastapi.testclient import TestClient

from domain.model.glucose_record import GlucoseRecord
from infrastructure.adapter.out.persistence.glucose_sqlalchemy_repository import (
    GlucoseSqlAlchemyRepository,
)

pytestmark = pytest.mark.integration


@pytest.fixture
def api_client():
    with (
        patch("app_factory.threading.Thread"),
        patch("app_factory.run_glucose_scheduler"),
        patch("app_factory.RabbitChannelProvider"),
        patch("app_factory.RabbitProcessedGlucoseEventPublisherService") as publisher_cls,
    ):
        publisher_cls.return_value = Mock()
        from app_factory import build_app

        with TestClient(build_app()) as client:
            yield client


def test_post_data_returns_empty_when_table_is_empty(api_client):
    # Act
    response = api_client.post(
        "/api/data",
        json={
            "patientId": "patient-1",
            "studyId": "study-1",
            "startDate": "2025-01-01T00:00:00",
            "endDate": "2025-12-31T23:59:59",
        },
    )

    # Assert
    assert response.status_code == 200
    assert response.json() == []


def test_post_data_returns_rows_persisted_in_postgres(api_client):
    # Arrange
    measured_at = datetime(2025, 3, 14, 10, 0, 0)
    GlucoseSqlAlchemyRepository().save(
        GlucoseRecord(
            patient_id="patient-1",
            study_id="study-1",
            glucose_value=6.2,
            # TFM (US #2): en mmol/L, porque antes se devolvía siempre «mg/dL» aunque se perdiera la unidad.
            unit="mmol/L",
            measured_at=measured_at,
        )
    )

    # Act
    response = api_client.post(
        "/api/data",
        json={
            "patientId": "patient-1",
            "studyId": "study-1",
            "startDate": "2025-03-01T00:00:00",
            "endDate": "2025-03-31T23:59:59",
        },
    )

    # Assert
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["patient_id"] == "patient-1"
    assert data[0]["glucose_value"] == 6.2
    assert data[0]["unit"] == "mmol/L"
    assert data[0]["data_type"] == "glucose"
