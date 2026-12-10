# TFM (US #2, tarea #5): el mapper de la entidad guarda y lee la unidad sin inventarla.
from datetime import datetime
from uuid import UUID

from domain.model.glucose_record import GlucoseRecord
from infrastructure.adapter.out.entity.processed_glucose_entity import ProcessedGlucoseEntity
from infrastructure.adapter.out.mapper.glucose_entity_mapper import GlucoseEntityMapper

_GID = UUID("550e8400-e29b-41d4-a716-446655440003")
_MEASURED_AT = datetime(2026, 3, 14, 10, 0, 0)


def _entity(unit):
    return ProcessedGlucoseEntity(
        id=_GID,
        patient_id="123",
        study_id="456",
        glucose_value=6.1,
        unit=unit,
        measured_at=_MEASURED_AT,
    )


def test_to_model_reads_stored_unit():
    record = GlucoseEntityMapper().to_model(_entity("mmol/L"))

    assert record.unit == "mmol/L"
    assert record.glucose_value == 6.1
    assert record.measured_at == _MEASURED_AT


def test_to_model_old_row_keeps_unit_none_instead_of_inventing_it():
    record = GlucoseEntityMapper().to_model(_entity(None))

    assert record.unit is None


def test_to_entity_includes_unit():
    record = GlucoseRecord(
        patient_id="123",
        study_id="456",
        glucose_value=120,
        unit="mg/dL",
        measured_at=_MEASURED_AT,
    )

    entity = GlucoseEntityMapper().to_entity(record)

    assert entity.unit == "mg/dL"
    assert entity.glucose_value == 120
    assert entity.measured_at == _MEASURED_AT
