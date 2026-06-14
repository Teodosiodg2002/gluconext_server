from datetime import datetime
from uuid import UUID

from domain.model.recommendation_record import RecommendationRecord


def test_recommendation_record_correct_values():
    # Arrange
    created_at = datetime(2025, 3, 14, 10, 30, 0)
    aid = UUID("550e8400-e29b-41d4-a716-446655440020")

    # Act
    record = RecommendationRecord(
        study_id="456",
        patient_id="123",
        analytic_id=aid,
        predicted_value=120.5,
        recommendation_text="Glucosa en rango objetivo.",
        created_at=created_at,
    )

    # Assert
    assert record.study_id == "456"
    assert record.patient_id == "123"
    assert record.analytic_id == aid
    assert record.predicted_value == 120.5
    assert record.recommendation_text == "Glucosa en rango objetivo."
    assert record.created_at == created_at
    assert record.id is None


def test_recommendation_record_with_id():
    # Arrange
    created_at = datetime(2025, 3, 14, 10, 30, 0)
    rid = UUID("550e8400-e29b-41d4-a716-446655440021")
    # Act
    record = RecommendationRecord(
        "456",
        "123",
        None,
        100.0,
        "Recomendación",
        created_at,
        id=rid,
    )

    # Assert
    assert record.id == rid
    assert record.analytic_id is None
