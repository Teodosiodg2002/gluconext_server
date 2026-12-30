# TFM (US #7, tarea #11): guardar y buscar de verdad, en una base de datos temporal creada con el mismo .sql y la
# misma imagen que GlucoNext. Necesita Docker. Los pacientes son inventados.
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import Mock, patch

import pytest

pytest.importorskip("testcontainers")

from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import text
from testcontainers.postgres import PostgresContainer

from application.service.analytics_service import AnalyticsService
from domain.model.analytic_record import AnalyticRecord
from infrastructure.adapter.entry.router.analytics_router import create_router
from infrastructure.adapter.out.persistence import analytics_sqlalchemy_repository as repository

pytestmark = pytest.mark.integration

SQL = Path(__file__).parents[4] / "infrastructure/deployment/postgres/init-glucose-model-analytics.sql"
STUDY = "33333333-3333-4333-8333-333333333333"
PATIENT = "11111111-1111-4111-8111-111111111111"
ANOTHER = "22222222-2222-4222-8222-222222222222"


def _docker_available() -> bool:
    try:
        import docker

        docker.from_env().ping()
        return True
    except Exception:
        return False


@pytest.fixture(scope="module")
def database():
    if not _docker_available():
        pytest.skip("Docker no está disponible para Testcontainers")
    container = PostgresContainer("timescale/timescaledb:2.26.2-pg17")
    container.with_volume_mapping(str(SQL), "/docker-entrypoint-initdb.d/01-init.sql", "ro")
    with container as postgres, patch.dict("os.environ", {
        "DB_USER": postgres.username,
        "DB_PASSWORD": postgres.password,
        "DB_HOST": postgres.get_container_host_ip(),
        "DB_PORT": str(postgres.get_exposed_port(5432)),
        "DB_NAME": postgres.dbname,
    }):
        repository.reset_engine_for_tests()
        yield repository.get_engine()
        repository.reset_engine_for_tests()


@pytest.fixture
def store(database):
    with database.begin() as connection:
        connection.execute(text("TRUNCATE glucose_model_analytics"))
    return repository.AnalyticsSqlAlchemyRepository()


def now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


def prediction(patient=PATIENT, model="modelo-2", value=153.16, at=None):
    return AnalyticRecord(STUDY, patient, value, model, at or now() + timedelta(hours=1))


def search(store, start, end, patient=PATIENT):
    """Lo mismo que pide la web, por la dirección de verdad."""
    app = FastAPI()
    app.include_router(create_router(AnalyticsService(Mock(), Mock(), store, Mock())), prefix="/api")
    question = {"patientId": patient, "studyId": STUDY, "startDate": start.isoformat(), "endDate": end.isoformat()}
    response = TestClient(app).post("/api/analytics-queries", json=question)
    assert response.status_code == 200
    return response.json()


def test_the_table_is_the_one_in_the_sql_file(database):
    """Si la creara el código, no sería una tabla de series temporales."""
    with database.connect() as connection:
        tables = connection.execute(text("SELECT hypertable_name FROM timescaledb_information.hypertables")).scalars().all()
    assert tables == ["glucose_model_analytics"]


def test_prediction_for_in_an_hour_is_found_right_now(store):
    [saved] = store.save_batch([prediction()])
    [found] = search(store, now() - timedelta(minutes=5), now() + timedelta(seconds=5))
    assert (found["id"], found["predicted_value"], found["model_name"]) == (str(saved.id), 153.16, "modelo-2")
    assert found["analytics_type"] == "glucose_model"


def test_each_patient_only_sees_their_own(store):
    store.save_batch([prediction(), prediction(ANOTHER, "modelo-1", 153.52)])
    found = search(store, now() - timedelta(minutes=5), now() + timedelta(seconds=5), ANOTHER)
    assert [(row["patient_id"], row["model_name"]) for row in found] == [(ANOTHER, "modelo-1")]


def test_repeated_prediction_is_saved_once(store):
    at = now() + timedelta(hours=1)
    assert len(store.save_batch([prediction(at=at)])) == 1
    assert store.save_batch([prediction(at=at)]) == []


def test_old_predictions_are_not_found(store):
    store.save_batch([prediction()])
    assert search(store, now() - timedelta(hours=3), now() - timedelta(hours=2)) == []
