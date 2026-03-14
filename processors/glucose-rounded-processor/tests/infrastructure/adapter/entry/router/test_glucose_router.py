from datetime import datetime
from unittest.mock import Mock

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from application.service.glucose_service import GlucoseService
from domain.model.glucose_record import GlucoseRecord
from infrastructure.adapter.entry.router.glucose_router import create_router


@pytest.fixture
def mock_repo():
    repo = Mock()
    measured_at = datetime(2025, 3, 14, 10, 0, 0)
    measured_at_rounded = datetime(2025, 3, 14, 10, 0, 0)
    repo.fetch.return_value = [
        GlucoseRecord("p1", "s1", 100.0, measured_at, id=1, measured_at_rounded=measured_at_rounded),
    ]
    return repo


@pytest.fixture
def mock_processed_repo():
    return Mock()


@pytest.fixture
def api_client(mock_repo, mock_processed_repo):
    app = FastAPI()
    service = GlucoseService(mock_repo, mock_processed_repo)
    app.include_router(create_router(service), prefix="/api")
    return TestClient(app)


def test_post_data_devuelve_registros(api_client):
    response = api_client.post(
        "/api/data",
        json={
            "patientId": "p1",
            "studyId": "s1",
            "startDate": "2025-01-01T00:00:00",
            "endDate": "2025-03-14T23:59:59",
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["patient_id"] == "p1"
    assert data[0]["glucose_value"] == 100.0
    assert "measured_at_rounded" in data[0]
