from datetime import datetime
from unittest.mock import Mock
from uuid import UUID

import pytest

_TID = UUID("550e8400-e29b-41d4-a716-446655440032")
from fastapi import FastAPI
from fastapi.testclient import TestClient

from application.service.template_metric_service import TemplateMetricService
from domain.model.template_metric_record import TemplateMetricRecord
from infrastructure.adapter.entry.router.template_metric_router import create_router


@pytest.fixture
def mock_repo():
    repo = Mock()
    repo.fetch.return_value = [
        TemplateMetricRecord(
            patient_id="123",
            study_id="456",
            measure_value=10.0,
            measured_at=datetime(2025, 3, 14, 10, 0, 0),
            id=_TID,
        ),
    ]
    return repo


@pytest.fixture
def api_client(mock_repo):
    app = FastAPI()
    service = TemplateMetricService(mock_repo)
    app.include_router(create_router(service), prefix="/api")
    return TestClient(app)


def test_post_data(api_client, mock_repo):
    start = datetime(2025, 1, 1, 0, 0, 0).isoformat()
    end = datetime(2025, 3, 14, 23, 59, 59).isoformat()
    expected = [
        TemplateMetricRecord(
            patient_id="123",
            study_id="456",
            measure_value=10.0,
            measured_at=datetime(2025, 3, 14, 10, 0, 0),
            id=_TID,
        ),
    ]
    mock_repo.fetch.return_value = expected
    response = api_client.post(
        "/api/data",
        json={
            "patientId": "123",
            "studyId": "456",
            "startDate": start,
            "endDate": end,
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["patient_id"] == "123"
    assert data[0]["measure_value"] == 10.0


def test_post_data_returns_empty_list_when_not_found(api_client, mock_repo):
    mock_repo.fetch.return_value = []

    response = api_client.post(
        "/api/data",
        json={
            "patientId": "123",
            "studyId": "456",
            "startDate": "2025-01-01T00:00:00",
            "endDate": "2025-03-14T23:59:59",
        },
    )

    assert response.status_code == 200
    assert response.json() == []
