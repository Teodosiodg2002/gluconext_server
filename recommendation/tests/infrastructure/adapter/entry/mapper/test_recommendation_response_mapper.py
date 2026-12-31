from datetime import datetime, timezone
from uuid import UUID

from domain.model.recommendation_record import RecommendationRecord
from infrastructure.adapter.entry.mapper.recommendation_response_mapper import (
    RecommendationResponseMapper,
)


def test_to_response():
    # Arrange
    created_at = datetime(2025, 3, 14, 10, 30, 0, tzinfo=timezone.utc)
    rid = UUID("550e8400-e29b-41d4-a716-446655440030")
    aid = UUID("550e8400-e29b-41d4-a716-446655440031")
    sid = UUID("550e8400-e29b-41d4-a716-446655440032")
    pid = UUID("550e8400-e29b-41d4-a716-446655440033")
    record = RecommendationRecord(
        sid,
        pid,
        aid,
        120.5,
        "Glucosa en rango objetivo. Mantener hábitos actuales.",
        created_at,
        id=rid,
    )

    mapper = RecommendationResponseMapper()
    # Act
    response = mapper.to_dto(record)

    # Assert
    assert response.id == rid
    assert response.patient_id == pid
    assert response.study_id == sid
    assert response.analytic_id == aid
    assert response.analytic_ids == [aid]  # TFM (US #7, tarea #14)
    assert response.predicted_value == 120.5
    assert response.recommendation_text == (
        "Glucosa en rango objetivo. Mantener hábitos actuales."
    )
    assert response.created_at == int(created_at.replace(tzinfo=timezone.utc).timestamp() * 1000)
