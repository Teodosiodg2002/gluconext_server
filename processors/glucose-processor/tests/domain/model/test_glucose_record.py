from datetime import datetime, timezone

from domain.model.glucose_record import GlucoseRecord

def test_glucose_record_correct_values():
    glucose_record = GlucoseRecord(
        patient_id="123",
        study_id="456",
        glucose_value=120,
        measured_at=datetime(2026, 3, 14, 10, 0, 0),
    )
    assert glucose_record.patient_id == "123"
    assert glucose_record.study_id == "456"
    assert glucose_record.glucose_value == 120
    assert glucose_record.measured_at == datetime(2026, 3, 14, 10, 0, 0)
    assert glucose_record.processed_at is None
    assert glucose_record.id is None

def test_glucose_record_to_dict():
    glucose_record = GlucoseRecord(
        id=1,
        processed_at=datetime(2026, 3, 14, 10, 0, 1),
        measured_at=datetime(2026, 3, 14, 10, 0, 0),
        patient_id="123",
        study_id="456",
        glucose_value=120,
    )
    assert glucose_record.to_dict() == {
        "id": 1,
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