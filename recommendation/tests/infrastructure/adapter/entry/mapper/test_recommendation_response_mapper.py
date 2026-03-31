from datetime import datetime, timezone

from domain.model.recommendation_record import RecommendationRecord
from infrastructure.adapter.entry.mapper.recommendation_response_mapper import RecommendationResponseMapper


def test_to_response():
    created_at = datetime(2025, 3, 14, 10, 30, 0)
    record = RecommendationRecord(
        "456", "123", 1, 120.5,
        "Glucosa en rango objetivo. Mantener hábitos actuales.",
        created_at,
        id=42,
    )

    mapper = RecommendationResponseMapper()
    response = mapper.to_response(record)

    assert response.id == 42
    assert response.patient_id == "123"
    assert response.study_id == "456"
    assert response.analytic_id == 1
    assert response.predicted_value == 120.5
    assert response.recommendation_text == "Glucosa en rango objetivo. Mantener hábitos actuales."
    assert response.created_at == int(
        created_at.replace(tzinfo=timezone.utc).timestamp() * 1000
    )
