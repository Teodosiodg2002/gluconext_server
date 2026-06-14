from datetime import datetime, timezone

from application.dto.step_message_dto import StepMessageDto
from application.mapper.step_message_dto_mapper import StepMessageDtoMapper


def test_to_model():
    # Arrange
    dto = StepMessageDto(
        patient_id="123",
        study_id="456",
        source_id=1,
        event_id="evt-1",
        measured_at=int(
            datetime(2026, 3, 14, 10, 0, 0, tzinfo=timezone.utc).timestamp() * 1000
        ),
        payload={"steps": 7500.0, "unit": "count"},
    )
    mapper = StepMessageDtoMapper()
    # Act
    record = mapper.to_model(dto)

    # Assert
    assert record.patient_id == "123"
    assert record.study_id == "456"
    assert record.step_count == 7500
    assert record.measured_at == datetime(2026, 3, 14, 10, 0, 0)
