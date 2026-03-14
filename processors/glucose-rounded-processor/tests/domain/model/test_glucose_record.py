from datetime import datetime

from domain.model.glucose_record import GlucoseRecord


def test_glucose_record_crea_con_valores_correctos():
    measured_at = datetime(2025, 3, 14, 10, 30, 0)
    record = GlucoseRecord("patient-1", "study-1", 120.5, measured_at)

    assert record.patient_id == "patient-1"
    assert record.study_id == "study-1"
    assert record.glucose_value == 120.5
    assert record.measured_at == measured_at
    assert record.id is None
    assert record.measured_at_rounded is None
    assert record.processed_at is None


def test_glucose_record_con_id_measured_at_rounded_y_processed_at():
    measured_at = datetime(2025, 3, 14, 10, 30, 0)
    measured_at_rounded = datetime(2025, 3, 14, 10, 15, 0)
    processed_at = datetime(2025, 3, 14, 10, 31, 0)
    record = GlucoseRecord(
        "p1", "s1", 100.0, measured_at,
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
        "p1", "s1", 120.5, measured_at,
        id=1,
        measured_at_rounded=measured_at_rounded,
    )

    result = record.to_dict()

    assert result["patient_id"] == "p1"
    assert result["study_id"] == "s1"
    assert result["glucose_value"] == 120.5
    assert result["id"] == 1
    assert result["measured_at"] == measured_at.timestamp() * 1000
    assert result["measured_at_rounded"] == measured_at_rounded.timestamp() * 1000
    assert result["processed_at"] is None
