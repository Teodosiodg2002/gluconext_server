# TFM (US #7, tarea #11): tests de lo que contesta la Analytics a quien le pide las predicciones.
from datetime import datetime
from unittest.mock import Mock
from uuid import UUID

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from domain.model.analytic_record import AnalyticRecord
from infrastructure.adapter.entry.router.analytics_router import create_router

ID = "550e8400-e29b-41d4-a716-446655440000"


@pytest.fixture
def service():
    return Mock()


def ask(service):
    app = FastAPI()
    app.include_router(create_router(service), prefix="/api")
    return TestClient(app).post("/api/analytics-queries", json={"patientId": "marta", "studyId": "estudio"})


def test_answer_says_which_model_made_the_prediction(service):
    record = AnalyticRecord("estudio", "marta", 153.2, "modelo-2", datetime(2026, 12, 30, 13), UUID(ID))
    service.get_analytics_data.return_value = [record]
    response = ask(service)
    assert response.status_code == 200
    assert response.json() == [{
        "id": ID, "study_id": "estudio", "patient_id": "marta", "predicted_value": 153.2,
        "predicted_at": 1798635600000, "analytics_type": "glucose_model", "model_name": "modelo-2",
    }]
    assert service.get_analytics_data.call_args.args[0].patient_id == "marta"


def test_no_predictions(service):
    service.get_analytics_data.return_value = []
    assert ask(service).json() == []
