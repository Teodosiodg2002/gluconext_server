from datetime import datetime

from infrastructure.adapter.entry.dto.glucose_message_dto import GlucoseMessageDto
from infrastructure.adapter.entry.mapper.glucose_message_dto_mapper import GlucoseMessageDtoMapper


def test_to_model_convierte_dto_a_glucose_record():
    dto = GlucoseMessageDto(
        patient_id="patient-1",
        study_id="study-1",
        glucose_mg_dl=120.5,
        timestamp=1710000000000,
    )
    mapper = GlucoseMessageDtoMapper()
    record = mapper.to_model(dto)

    assert record.patient_id == "patient-1"
    assert record.study_id == "study-1"
    assert record.glucose_value == 120.5
    assert record.measured_at == datetime.fromtimestamp(1710000000000 / 1000)
