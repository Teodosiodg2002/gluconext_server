from datetime import datetime, timezone

from domain.model.step_record import StepRecord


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
        id=1,
        processed_at=datetime(2026, 3, 14, 10, 0, 1),
        measured_at=datetime(2026, 3, 14, 10, 0, 0),
        patient_id="123",
        study_id="456",
        step_count=1000,
    )
    assert record.to_dict() == {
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
        "step_count": 1000,
    }
