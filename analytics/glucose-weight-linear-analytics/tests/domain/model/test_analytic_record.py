from uuid import UUID

from domain.model.analytic_record import AnalyticRecord


def test_analytic_record_basic_fields():
    rec_id = UUID("550e8400-e29b-41d4-a716-446655440001")
    record = AnalyticRecord("456", "123", 120.5, id=rec_id)

    assert record.study_id == "456"
    assert record.patient_id == "123"
    assert record.predicted_value == 120.5
    assert record.id == rec_id
    assert record.predicted_at is not None
