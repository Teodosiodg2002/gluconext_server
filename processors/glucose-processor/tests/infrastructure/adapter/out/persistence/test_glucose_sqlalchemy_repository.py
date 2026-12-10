# TFM (US #2, tarea #5): guardado y lectura de la unidad en el repositorio, con mocks (sin Docker ni BD).
from datetime import datetime
from unittest.mock import MagicMock, Mock
from uuid import UUID

import pytest

import infrastructure.adapter.out.persistence.glucose_sqlalchemy_repository as repository_module
from domain.model.criteria import Criteria
from domain.model.glucose_record import GlucoseRecord
from infrastructure.adapter.out.entity.processed_glucose_entity import ProcessedGlucoseEntity
from infrastructure.adapter.out.persistence.glucose_sqlalchemy_repository import (
    GlucoseSqlAlchemyRepository,
)

_MEASURED_AT = datetime(2026, 3, 14, 10, 0, 0)


@pytest.fixture
def session(monkeypatch):
    """Sustituye el motor y la sesión de SQLAlchemy; devuelve la sesión simulada."""
    fake_session = MagicMock()
    session_factory = MagicMock()
    session_factory.return_value.__enter__.return_value = fake_session
    monkeypatch.setattr(repository_module, "get_engine", Mock())
    monkeypatch.setattr(repository_module, "Session", session_factory)
    return fake_session


def test_save_batch_sends_unit_to_the_insert(monkeypatch, session):
    insert = Mock()
    monkeypatch.setattr(repository_module, "insert", insert)
    record = GlucoseRecord(
        patient_id="123",
        study_id="456",
        glucose_value=120,
        unit="mg/dL",
        measured_at=_MEASURED_AT,
    )

    saved = GlucoseSqlAlchemyRepository().save_batch([record])

    rows = insert.return_value.values.call_args[0][0]
    assert rows[0]["unit"] == "mg/dL"
    assert rows[0]["glucose_value"] == 120
    session.execute.assert_called_once()
    session.commit.assert_called_once()
    assert saved == [record]


def test_fetch_reads_real_unit_and_none_for_old_rows(session):
    session.execute.return_value.scalars.return_value.all.return_value = [
        ProcessedGlucoseEntity(
            id=UUID("550e8400-e29b-41d4-a716-446655440004"),
            patient_id="123",
            study_id="456",
            glucose_value=6.1,
            unit="mmol/L",
            measured_at=_MEASURED_AT,
        ),
        ProcessedGlucoseEntity(
            id=UUID("550e8400-e29b-41d4-a716-446655440005"),
            patient_id="123",
            study_id="456",
            glucose_value=110,
            unit=None,
            measured_at=_MEASURED_AT,
        ),
    ]

    records = GlucoseSqlAlchemyRepository().fetch(Criteria(patient_id="123"))

    assert [record.unit for record in records] == ["mmol/L", None]
