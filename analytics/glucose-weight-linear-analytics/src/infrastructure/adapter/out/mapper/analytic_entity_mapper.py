from domain.model.analytic_record import AnalyticRecord
from infrastructure.adapter.out.entity.analytic_entity import AnalyticEntity

class AnalyticEntityMapper:
    def to_model(self, entity: AnalyticEntity) -> AnalyticRecord:
        return AnalyticRecord(
            id=entity.id,
            study_id=str(entity.study_id),
            patient_id=str(entity.patient_id),
            predicted_value=entity.predicted_value,
            predicted_at=entity.predicted_at,
        )

    def to_entity(self, record: AnalyticRecord) -> AnalyticEntity:
        return AnalyticEntity(
            study_id=record.study_id,
            patient_id=record.patient_id,
            predicted_value=record.predicted_value,
            predicted_at=record.predicted_at,
        )
        