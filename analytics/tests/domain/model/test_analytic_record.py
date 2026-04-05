from datetime import datetime
from uuid import UUID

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
    rec_id = UUID("550e8400-e29b-41d4-a716-446655440001")
    record = AnalyticRecord(
        "456",
        "123",
        100.0,
        predicted_at,
        id=rec_id,
        processed_at=processed_at,
    )

    assert record.id == rec_id
    assert record.processed_at == processed_at
