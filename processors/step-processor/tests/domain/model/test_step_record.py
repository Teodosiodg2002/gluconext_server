from datetime import datetime, timezone
from uuid import UUID

from domain.model.step_record import StepRecord

_SID = UUID("550e8400-e29b-41d4-a716-446655440010")


def test_step_record_correct_values():
    # Arrange
    # Act
    record = StepRecord(
        patient_id="123",
        study_id="456",
        step_count=8500,
        unit="count",
        measured_at=datetime(2026, 3, 14, 10, 0, 0),
    )
    # Assert
    assert record.patient_id == "123"
    assert record.study_id == "456"
    assert record.step_count == 8500
    assert record.unit == "count"
    assert record.measured_at == datetime(2026, 3, 14, 10, 0, 0)
    assert record.id is None


def test_step_record_to_dict():
    # Arrange
    measured_at = datetime(2026, 3, 14, 10, 0, 0)
    record = StepRecord(
        patient_id="123",
        study_id="456",
        step_count=1000,
        unit="count",
        measured_at=measured_at,
        id=_SID,
    )
    # Act
    result = record.to_dict()
    # Assert
    assert result == {
        "id": str(_SID),
        "patient_id": "123",
        "study_id": "456",
        "step_count": 1000,
        "unit": "count",
        "measured_at": measured_at.replace(tzinfo=timezone.utc).timestamp() * 1000,
    }
