# TFM (US #7, tarea #11): como en glucose-weight-linear-analytics, con el nombre del modelo.
from domain.model.analytic_record import AnalyticRecord
from infrastructure.adapter.out.entity.analytic_entity import AnalyticEntity

class AnalyticEntityMapper:
    def to_model(self, entity: AnalyticEntity) -> AnalyticRecord:
        return AnalyticRecord(
            id=entity.id,
            study_id=str(entity.study_id),
            patient_id=str(entity.patient_id),
            predicted_value=entity.predicted_value,
            model_name=entity.model_name,
            predicted_at=entity.predicted_at,
        )
