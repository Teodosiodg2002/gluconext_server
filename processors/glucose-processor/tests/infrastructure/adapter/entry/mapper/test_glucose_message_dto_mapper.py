from datetime import datetime, timezone

from application.dto.glucose_message_dto import GlucoseMessageDto
from application.mapper.glucose_message_dto_mapper import GlucoseMessageDtoMapper


def test_to_model():
    # Arrange
    dto = GlucoseMessageDto(
        data_type="glucose",
        patient_id="123",
        study_id="456",
        measured_at=int(
            datetime(2026, 3, 14, 10, 0, 0, tzinfo=timezone.utc).timestamp() * 1000_000
        ),
        source_id=1,
        event_id="evt-1",
        payload={"value": 120.5, "unit": "mg/dL"},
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


# TFM (US #2, tarea #5): se guarda la unidad ya traducida a OmH.
def test_to_model_translates_mobile_unit():
    dto = GlucoseMessageDto(
        data_type="glucose",
        patient_id="123",
        study_id="456",
        measured_at=int(datetime(2026, 3, 14, 10, 0, 0, tzinfo=timezone.utc).timestamp() * 1000_000),
        source_id=1,
        event_id="evt-1",
        payload={"value": 120, "unit": "mgdl"},
    )

    assert GlucoseMessageDtoMapper().to_model(dto).unit == "mg/dL"
