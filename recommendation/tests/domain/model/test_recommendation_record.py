from datetime import datetime

from domain.model.recommendation_record import RecommendationRecord


def test_recommendation_record_correct_values():
    created_at = datetime(2025, 3, 14, 10, 30, 0)
    record = RecommendationRecord(
        study_id="456",
        patient_id="123",
        analytic_id=42,
        predicted_value=120.5,
        recommendation_text="Glucosa en rango objetivo.",
        created_at=created_at,
    )

    assert record.study_id == "456"
    assert record.patient_id == "123"
    assert record.analytic_id == 42
    assert record.predicted_value == 120.5
    assert record.recommendation_text == "Glucosa en rango objetivo."
    assert record.created_at == created_at
    assert record.id is None


def test_recommendation_record_with_id():
    created_at = datetime(2025, 3, 14, 10, 30, 0)
    record = RecommendationRecord(
        "456", "123", None, 100.0, "Recomendación", created_at, id=1
    )

    assert record.id == 1
    assert record.analytic_id is None
