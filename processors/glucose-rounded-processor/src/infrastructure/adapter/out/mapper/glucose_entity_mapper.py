from domain.model.glucose_record import GlucoseRecord
from infrastructure.adapter.out.entity.processed_glucose_entity import ProcessedGlucoseRoundedEntity

class GlucoseEntityMapper:
    def to_model(self, record: ProcessedGlucoseRoundedEntity) -> GlucoseRecord:
        return GlucoseRecord(
            id=record.id,
            patient_id=str(record.patient_id),
            study_id=str(record.study_id),
            glucose_value=record.glucose_value,
            unit="mg/dL",
            measured_at=record.measured_at,
            measured_at_rounded=record.measured_at_rounded,
        )

    def to_entity(self, record: GlucoseRecord) -> ProcessedGlucoseRoundedEntity:
        return ProcessedGlucoseRoundedEntity(
            patient_id=record.patient_id,
            study_id=record.study_id,
            glucose_value=record.glucose_value,
            measured_at=record.measured_at,
            measured_at_rounded=record.measured_at_rounded,
        )