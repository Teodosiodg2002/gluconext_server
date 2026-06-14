from uuid import UUID

from domain.model.analytic_record import AnalyticRecord


def test_analytic_record_basic_fields():
    # Arrange
    from datetime import datetime

    rec_id = UUID("550e8400-e29b-41d4-a716-446655440001")
    at = datetime(2025, 3, 14, 10, 30, 0)
    # Act
    record = AnalyticRecord("456", "123", 120.5, at, id=rec_id)

    # Assert
    assert record.study_id == "456"
    assert record.patient_id == "123"
    assert record.predicted_value == 120.5
    assert record.id == rec_id
    assert record.predicted_at == at
