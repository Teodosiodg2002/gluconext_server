from datetime import datetime, timezone

from domain.model.glucose_record import GlucoseRecord


def test_glucose_record_correct_values():
    measured_at = datetime(2025, 3, 14, 10, 30, 0)
    record = GlucoseRecord("123", "456", 120.5, measured_at)

    assert record.patient_id == "123"
    assert record.study_id == "456"
    assert record.glucose_value == 120.5
    assert record.measured_at == measured_at
    assert record.id is None
    assert record.measured_at_rounded is None
    assert record.processed_at is None


def test_glucose_record_with_id_measured_at_rounded_and_processed_at():
    measured_at = datetime(2025, 3, 14, 10, 30, 0)
    measured_at_rounded = datetime(2025, 3, 14, 10, 15, 0)
    processed_at = datetime(2025, 3, 14, 10, 31, 0)
    record = GlucoseRecord(
        "123", "456", 100.0, measured_at,
        id=42,
        measured_at_rounded=measured_at_rounded,
        processed_at=processed_at,
    )

    assert record.id == 42
    assert record.measured_at_rounded == measured_at_rounded
    assert record.processed_at == processed_at


def test_glucose_record_to_dict():
    measured_at = datetime(2025, 3, 14, 10, 30, 0)
    measured_at_rounded = datetime(2025, 3, 14, 10, 15, 0)
    record = GlucoseRecord(
        "123", "456", 120.5, measured_at,
        id=1,
        measured_at_rounded=measured_at_rounded,
    )

    result = record.to_dict()

    assert result["patient_id"] == "123"
    assert result["study_id"] == "456"
    assert result["glucose_value"] == 120.5
    assert result["id"] == 1
    assert result["measured_at"] == (
        measured_at.replace(tzinfo=timezone.utc).timestamp() * 1000
    )
    assert result["measured_at_rounded"] == (
        measured_at_rounded.replace(tzinfo=timezone.utc).timestamp() * 1000
    )
    assert result["processed_at"] is None
