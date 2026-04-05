from datetime import datetime, timezone
from uuid import UUID

from domain.model.step_record import StepRecord

_SID = UUID("550e8400-e29b-41d4-a716-446655440010")


def test_step_record_correct_values():
    record = StepRecord(
        patient_id="123",
        study_id="456",
        step_count=8500,
        measured_at=datetime(2026, 3, 14, 10, 0, 0),
    )
    assert record.patient_id == "123"
    assert record.study_id == "456"
    assert record.step_count == 8500
    assert record.measured_at == datetime(2026, 3, 14, 10, 0, 0)
    assert record.processed_at is None
    assert record.id is None


def test_step_record_to_dict():
    record = StepRecord(
        id=_SID,
        processed_at=datetime(2026, 3, 14, 10, 0, 1),
        measured_at=datetime(2026, 3, 14, 10, 0, 0),
        patient_id="123",
        study_id="456",
        step_count=1000,
    )
    assert record.to_dict() == {
        "id": str(_SID),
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
        "step_count": 1000,
    }
