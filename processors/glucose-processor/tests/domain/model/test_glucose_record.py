from datetime import datetime, timezone
from uuid import UUID

import pytest

from domain.model.glucose_record import GlucoseRecord

_GID = UUID("550e8400-e29b-41d4-a716-446655440001")


def test_glucose_record_correct_values():
    # Arrange
    glucose_record = GlucoseRecord(
        patient_id="123",
        study_id="456",
        glucose_value=120,
        unit="mg/dL",
        measured_at=datetime(2026, 3, 14, 10, 0, 0),
    # Act
    )
    # Assert
    assert glucose_record.patient_id == "123"
    assert glucose_record.study_id == "456"
    assert glucose_record.glucose_value == 120
    assert glucose_record.unit == "mg/dL"
    assert glucose_record.measured_at == datetime(2026, 3, 14, 10, 0, 0)
    assert glucose_record.id is None


def test_glucose_record_to_dict():
    # Arrange
    glucose_record = GlucoseRecord(
        id=_GID,
        unit="mg/dL",
        measured_at=datetime(2026, 3, 14, 10, 0, 0),
        patient_id="123",
        study_id="456",
        glucose_value=120,
    # Act
    )
    # Assert
    assert glucose_record.to_dict() == {
        "id": str(_GID),
        "unit": "mg/dL",
        "measured_at": datetime(2026, 3, 14, 10, 0, 0)
        .replace(tzinfo=timezone.utc)
        .timestamp()
        * 1000,
        "patient_id": "123",
        "study_id": "456",
        "glucose_value": 120,
    }


# TFM (US #2, tarea #5): la unidad solo puede faltar en filas antiguas; si viene, no puede estar vacía.
def _record(**changes):
    values = {"patient_id": "123", "study_id": "456", "glucose_value": 120, "unit": "mg/dL",
              "measured_at": datetime(2026, 3, 14, 10, 0, 0)}
    values.update(changes)
    return GlucoseRecord(**values)


def test_glucose_record_unit_none_is_kept_for_old_rows():
    assert _record(unit=None).unit is None


@pytest.mark.parametrize("unit", ["", "   "])
def test_glucose_record_empty_unit_is_rejected(unit):
    with pytest.raises(ValueError, match="unit must not be empty"):
        _record(unit=unit)


@pytest.mark.parametrize("glucose_value", [0, -5])
def test_glucose_record_non_positive_value_is_rejected(glucose_value):
    with pytest.raises(ValueError, match="greater than 0"):
        _record(glucose_value=glucose_value)
