from datetime import datetime, timezone

from infrastructure.adapter.entry.dto.step_message_dto import StepMessageDto
from infrastructure.adapter.entry.mapper.step_message_dto_mapper import (
    StepMessageDtoMapper,
)


def test_to_model():
    dto = StepMessageDto(
        patient_id="123",
        study_id="456",
        step_count=7500,
        timestamp=int(
            datetime(2026, 3, 14, 10, 0, 0, tzinfo=timezone.utc).timestamp() * 1000
        ),
    )
    mapper = StepMessageDtoMapper()
    record = mapper.to_model(dto)

    assert record.patient_id == "123"
    assert record.study_id == "456"
    assert record.step_count == 7500
    assert record.measured_at == datetime(2026, 3, 14, 10, 0, 0)
