from datetime import datetime, timezone
from uuid import UUID

from domain.model.glucose_record import GlucoseRecord

_GID = UUID("550e8400-e29b-41d4-a716-446655440001")

def test_glucose_record_correct_values():
    glucose_record = GlucoseRecord(
        patient_id="123",
        study_id="456",
        glucose_value=120,
        unit="mg/dL",
        measured_at=datetime(2026, 3, 14, 10, 0, 0),
    )
    assert glucose_record.patient_id == "123"
    assert glucose_record.study_id == "456"
    assert glucose_record.glucose_value == 120
    assert glucose_record.unit == "mg/dL"
    assert glucose_record.measured_at == datetime(2026, 3, 14, 10, 0, 0)
    assert glucose_record.processed_at is None
    assert glucose_record.id is None

def test_glucose_record_to_dict():
    glucose_record = GlucoseRecord(
        id=_GID,
        unit="mg/dL",
        processed_at=datetime(2026, 3, 14, 10, 0, 1),
        measured_at=datetime(2026, 3, 14, 10, 0, 0),
        patient_id="123",
        study_id="456",
        glucose_value=120,
    )
    assert glucose_record.to_dict() == {
        "id": str(_GID),
        "unit": "mg/dL",
        "processed_at": datetime(2026, 3, 14, 10, 0, 1)
        .replace(tzinfo=timezone.utc)
        .timestamp()
        * 1000,
        "measured_at": datetime(2026, 3, 14, 10, 0, 0)
        .replace(tzinfo=timezone.utc)
        .timestamp()
        * 1000,
        "patient_id": "123",
        "study_id": "456",
        "glucose_value": 120,
    }