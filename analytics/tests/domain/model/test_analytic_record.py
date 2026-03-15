from datetime import datetime

from domain.model.analytic_record import AnalyticRecord


def test_analytic_record_correct_values():
    predicted_at = datetime(2025, 3, 14, 10, 30, 0)
    record = AnalyticRecord("456", "123", 120.5, predicted_at)

    assert record.study_id == "456"
    assert record.patient_id == "123"
    assert record.predicted_value == 120.5
    assert record.predicted_at == predicted_at
    assert record.id is None
    assert record.processed_at is None


def test_analytic_record_with_id_and_processed_at():
    predicted_at = datetime(2025, 3, 14, 10, 30, 0)
    processed_at = datetime(2025, 3, 14, 10, 31, 0)
    record = AnalyticRecord(
        "456", "123", 100.0, predicted_at,
        id=42,
        processed_at=processed_at,
    )

    assert record.id == 42
    assert record.processed_at == processed_at
