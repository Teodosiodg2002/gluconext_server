from domain.model.glucose_record import GlucoseRecord
from infrastructure.adapter.out.entity.processed_glucose_entity import (
    ProcessedGlucoseEntity,
)


class GlucoseEntityMapper:
    def to_model(self, entity: ProcessedGlucoseEntity) -> GlucoseRecord:
        return GlucoseRecord(
            id=entity.id,
            patient_id=entity.patient_id,
            study_id=entity.study_id,
            glucose_value=entity.glucose_value,
            measured_at=entity.measured_at,
            processed_at=entity.processed_at,
        )

    def to_entity(self, record: GlucoseRecord) -> ProcessedGlucoseEntity:
        return ProcessedGlucoseEntity(
            patient_id=record.patient_id,
            study_id=record.study_id,
            glucose_value=record.glucose_value,
            measured_at=record.measured_at,
            processed_at=record.processed_at,
        )
