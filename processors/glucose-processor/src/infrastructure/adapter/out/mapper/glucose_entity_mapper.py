from domain.model.glucose_record import GlucoseRecord
from infrastructure.adapter.out.entity.processed_glucose_entity import (
    ProcessedGlucoseEntity,
)


class GlucoseEntityMapper:
    def to_model(self, entity: ProcessedGlucoseEntity) -> GlucoseRecord:
        return GlucoseRecord(
            id=entity.id,
            patient_id=str(entity.patient_id),
            study_id=str(entity.study_id),
            glucose_value=entity.glucose_value,
            # TFM (US #2, tarea #4): la unidad guardada; None en filas antiguas (antes se inventaba «mg/dL»).
            unit=entity.unit,
            measured_at=entity.measured_at,
        )

    def to_entity(self, record: GlucoseRecord) -> ProcessedGlucoseEntity:
        # TFM (US #2, tarea #4): se añade la unidad y se quita processed_at, que no existe
        # ni en GlucoseRecord ni en la entidad (fallaba si se llamaba).
        return ProcessedGlucoseEntity(
            patient_id=record.patient_id,
            study_id=record.study_id,
            glucose_value=record.glucose_value,
            unit=record.unit,
            measured_at=record.measured_at,
        )
