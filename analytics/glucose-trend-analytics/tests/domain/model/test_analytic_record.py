from uuid import UUID

from domain.model.analytic_record import AnalyticRecord


def test_analytic_record_correct_values():
    # Arrange
    # Act
    record = AnalyticRecord("456", "123", "stable")

    # Assert
    assert record.study_id == "456"
    assert record.patient_id == "123"
    assert record.trend == "stable"
    assert record.id is None


def test_analytic_record_with_id():
    # Arrange
    rec_id = UUID("550e8400-e29b-41d4-a716-446655440001")
    # Act
    record = AnalyticRecord("456", "123", "down", id=rec_id)

    # Assert
    assert record.id == rec_id
    assert record.trend == "down"