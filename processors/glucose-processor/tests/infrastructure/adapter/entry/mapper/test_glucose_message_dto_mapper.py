from datetime import datetime, timezone

from infrastructure.adapter.entry.dto.glucose_message_dto import GlucoseMessageDto
from infrastructure.adapter.entry.mapper.glucose_message_dto_mapper import GlucoseMessageDtoMapper


def test_to_model():
    # Arrange
    dto = GlucoseMessageDto(
        patient_id="123",
        study_id="456",
        value=120.5,
        unit="mg/dL",
        measured_at=int(
            datetime(2026, 3, 14, 10, 0, 0, tzinfo=timezone.utc).timestamp() * 1000
        ),
    )
    # Act
    mapper = GlucoseMessageDtoMapper()
    record = mapper.to_model(dto)

    # Assert
    assert record.patient_id == "123"
    assert record.study_id == "456"
    assert record.glucose_value == 120.5
    assert record.unit == "mg/dL"
    assert record.measured_at == datetime(2026, 3, 14, 10, 0, 0)