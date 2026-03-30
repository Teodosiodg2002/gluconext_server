from datetime import datetime, timezone

from domain.model.glucose_record import GlucoseRecord
from infrastructure.adapter.entry.mapper.glucose_response_mapper import GlucoseResponseMapper


def test_to_response():
    # Arrange
    measured_at = datetime(2025, 3, 14, 10, 30, 0)
    record = GlucoseRecord(patient_id="123", study_id="456", glucose_value=120.5, measured_at=measured_at, id=42)
    # Act
    mapper = GlucoseResponseMapper()
    response = mapper.to_response(record)

    # Assert
    assert response.id == 42
    assert response.patient_id == "123"
    assert response.study_id == "456"
    assert response.glucose_value == 120.5
    assert response.measured_at == int(
        measured_at.replace(tzinfo=timezone.utc).timestamp() * 1000
    )