from datetime import datetime, timezone
from uuid import UUID

from domain.model.analytic_record import AnalyticRecord
from infrastructure.adapter.entry.mapper.analytics_response_mapper import AnalyticsResponseMapper


def test_to_response():
    predicted_at = datetime(2025, 3, 14, 10, 30, 0)
    rec_id = UUID("550e8400-e29b-41d4-a716-446655440000")
    record = AnalyticRecord("456", "123", 120.5, predicted_at, id=rec_id)

    mapper = AnalyticsResponseMapper()
    response = mapper.to_response(record)

    assert response.id == rec_id
    assert response.patient_id == "123"
    assert response.study_id == "456"
    assert response.predicted_value == 120.5
    assert response.predicted_at == int(
        predicted_at.replace(tzinfo=timezone.utc).timestamp() * 1000
    )
