from datetime import datetime, timezone
from uuid import UUID

from domain.model.step_record import StepRecord

_SID = UUID("550e8400-e29b-41d4-a716-446655440011")
from infrastructure.adapter.entry.mapper.step_response_mapper import (
    StepResponseMapper,
)


def test_to_response():
    # Arrange
    measured_at = datetime(2025, 3, 14, 10, 30, 0)
    record = StepRecord(
        patient_id="123",
        study_id="456",
        step_count=9000,
        unit="count",
        measured_at=measured_at,
        id=_SID,
    )
    mapper = StepResponseMapper()
    # Act
    response = mapper.to_response(record)

    # Assert
    assert response.id == _SID
    assert response.patient_id == "123"
    assert response.study_id == "456"
    assert response.step_count == 9000
    assert response.unit == "count"
    assert response.data_type == "step"
    assert response.measured_at == int(
        measured_at.replace(tzinfo=timezone.utc).timestamp() * 1000
    )
