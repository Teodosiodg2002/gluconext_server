from datetime import datetime, timezone

from domain.model.analytic_record import AnalyticRecord
from infrastructure.adapter.entry.mapper.analytics_response_mapper import AnalyticsResponseMapper


def test_to_response():
    predicted_at = datetime(2025, 3, 14, 10, 30, 0)
    record = AnalyticRecord("456", "123", 120.5, predicted_at, id=42)

    mapper = AnalyticsResponseMapper()
    response = mapper.to_response(record)

    assert response.id == 42
    assert response.patient_id == "123"
    assert response.study_id == "456"
    assert response.predicted_value == 120.5
    assert response.predicted_at == int(
        predicted_at.replace(tzinfo=timezone.utc).timestamp() * 1000
    )
