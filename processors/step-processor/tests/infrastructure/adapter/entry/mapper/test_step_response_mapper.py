from datetime import datetime, timezone

from domain.model.step_record import StepRecord
from infrastructure.adapter.entry.mapper.step_response_mapper import (
    StepResponseMapper,
)


def test_to_response():
    measured_at = datetime(2025, 3, 14, 10, 30, 0)
    record = StepRecord(
        patient_id="123",
        study_id="456",
        step_count=9000,
        measured_at=measured_at,
        id=42,
    )
    mapper = StepResponseMapper()
    response = mapper.to_response(record)

    assert response.id == 42
    assert response.patient_id == "123"
    assert response.study_id == "456"
    assert response.step_count == 9000
    assert response.measured_at == int(
        measured_at.replace(tzinfo=timezone.utc).timestamp() * 1000
    )
