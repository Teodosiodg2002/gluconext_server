from uuid import UUID

from domain.model.analytic_record import AnalyticRecord
from infrastructure.adapter.entry.mapper.analytics_response_mapper import AnalyticsResponseMapper


def test_to_response():
    # Arrange
    rec_id = UUID("550e8400-e29b-41d4-a716-446655440000")
    record = AnalyticRecord("456", "123", "stable", id=rec_id)

    mapper = AnalyticsResponseMapper()
    # Act
    response = mapper.to_response(record)

    # Assert
    assert response.id == rec_id
    assert response.patient_id == "123"
    assert response.study_id == "456"
    assert response.trend == "stable"
