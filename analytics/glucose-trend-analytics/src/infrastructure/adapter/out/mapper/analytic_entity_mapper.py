from domain.model.analytic_record import AnalyticRecord
from infrastructure.adapter.out.entity.analytic_entity import AnalyticEntity

class AnalyticEntityMapper:
    def to_model(self, entity: AnalyticEntity) -> AnalyticRecord:
        return AnalyticRecord(
            id=entity.id,
            study_id=str(entity.study_id),
            patient_id=str(entity.patient_id),
            trend=entity.trend,
        )

    def to_entity(self, record: AnalyticRecord) -> AnalyticEntity:
        return AnalyticEntity(
            study_id=record.study_id,
            patient_id=record.patient_id,
            trend=record.trend,
        )
        