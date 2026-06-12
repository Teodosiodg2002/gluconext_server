from datetime import datetime, timezone
from uuid import UUID

from domain.model.glucose_record import GlucoseRecord

_RGID = UUID("550e8400-e29b-41d4-a716-446655440022")
from infrastructure.adapter.entry.mapper.glucose_response_mapper import GlucoseResponseMapper


def test_to_response():
    # Arrange
    measured_at = datetime(2025, 3, 14, 10, 30, 0)
    measured_at_rounded = datetime(2025, 3, 14, 10, 15, 0)
    record = GlucoseRecord(
        "123", "456", 120.5, "mg/dL", measured_at,
        id=_RGID,
        measured_at_rounded=measured_at_rounded,
    )

    mapper = GlucoseResponseMapper()
    # Act
    response = mapper.to_response(record)

    # Assert
    assert response.id == _RGID
    assert response.patient_id == "123"
    assert response.study_id == "456"
    assert response.glucose_value == 120.5
    assert response.unit == "mg/dL"
    assert response.data_type == "glucose_rounded"
    assert response.measured_at == int(
        measured_at.replace(tzinfo=timezone.utc).timestamp() * 1000
    )
    assert response.measured_at_rounded == int(
        measured_at_rounded.replace(tzinfo=timezone.utc).timestamp() * 1000
    )
