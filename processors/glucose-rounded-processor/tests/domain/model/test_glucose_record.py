from datetime import datetime, timezone
from uuid import UUID

from domain.model.glucose_record import GlucoseRecord

_RGID = UUID("550e8400-e29b-41d4-a716-446655440020")
_RGID2 = UUID("550e8400-e29b-41d4-a716-446655440021")


def test_glucose_record_correct_values():
    # Arrange
    measured_at = datetime(2025, 3, 14, 10, 30, 0)
    # Act
    record = GlucoseRecord("123", "456", 120.5, "mg/dL", measured_at)

    # Assert
    assert record.patient_id == "123"
    assert record.study_id == "456"
    assert record.glucose_value == 120.5
    assert record.unit == "mg/dL"
    assert record.measured_at == measured_at
    assert record.id is None
    assert record.measured_at_rounded is None


def test_glucose_record_with_id_and_measured_at_rounded():
    # Arrange
    measured_at = datetime(2025, 3, 14, 10, 30, 0)
    measured_at_rounded = datetime(2025, 3, 14, 10, 15, 0)
    # Act
    record = GlucoseRecord(
        "123",
        "456",
        100.0,
        "mg/dL",
        measured_at,
        id=_RGID,
        measured_at_rounded=measured_at_rounded,
    )

    # Assert
    assert record.id == _RGID
    assert record.unit == "mg/dL"
    assert record.measured_at_rounded == measured_at_rounded


def test_glucose_record_to_dict():
    # Arrange
    measured_at = datetime(2025, 3, 14, 10, 30, 0)
    measured_at_rounded = datetime(2025, 3, 14, 10, 15, 0)
    record = GlucoseRecord(
        "123",
        "456",
        120.5,
        "mg/dL",
        measured_at,
        id=_RGID2,
        measured_at_rounded=measured_at_rounded,
    )

    # Act
    result = record.to_dict()

    # Assert
    assert result["patient_id"] == "123"
    assert result["study_id"] == "456"
    assert result["glucose_value"] == 120.5
    assert result["id"] == str(_RGID2)
    assert result["measured_at"] == (
        measured_at.replace(tzinfo=timezone.utc).timestamp() * 1000
    )
    assert result["measured_at_rounded"] == (
        measured_at_rounded.replace(tzinfo=timezone.utc).timestamp() * 1000
    )
