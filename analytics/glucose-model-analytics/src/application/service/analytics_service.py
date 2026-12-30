# TFM (US #7, tarea #11): predice con el modelo que le toca a cada paciente. Sale de glucose-weight-linear-analytics.
import logging
from datetime import datetime, timedelta, timezone
from itertools import pairwise

from application.dto.processed_glucose_message_dto import ProcessedGlucoseMessageDto
from application.service.analytic_event_publisher_service import IAnalyticEventPublisherService
from application.service.glucose_model import READINGS_INTERVAL_MINUTES
from domain.exceptions import ModelSelectorUnavailable
from domain.model.analytic_record import AnalyticRecord
from domain.model.criteria import Criteria
from domain.model.data_search_query import DataSearchQuery
from domain.model.glucose_record import GlucoseRecord
from domain.repository.analytics_repository import IAnalyticsRepository
from domain.repository.data_source_repository import IDataSourceRepository
from domain.repository.model_selector import IModelSelector

logger = logging.getLogger(__name__)

INTERVAL = timedelta(minutes=READINGS_INTERVAL_MINUTES)


class AnalyticsService:
    def __init__(
        self,
        model_selector: IModelSelector,
        data_source_repository: IDataSourceRepository,
        analytics_repository: IAnalyticsRepository,
        analytic_publisher: IAnalyticEventPublisherService,
    ):
        self.model_selector = model_selector
        self.data_source_repository = data_source_repository
        self.analytics_repository = analytics_repository
        self.analytic_publisher = analytic_publisher

    def get_analytics_data(self, criteria: Criteria) -> list[AnalyticRecord]:
        return self.analytics_repository.fetch(criteria)

    def predict_values_batch(self, messages: list[ProcessedGlucoseMessageDto]) -> list[AnalyticRecord]:
        # Una predicción por paciente, aunque lleguen juntos varios avisos suyos: saldría la misma.
        patients = list(dict.fromkeys((message.study_id, message.patient_id) for message in messages))
        now = datetime.now(timezone.utc).replace(tzinfo=None)

        with_model = self._find_models(patients)
        # Cada modelo dice cuántas lecturas necesita; con 8, son las últimas dos horas.
        queries = [
            DataSearchQuery(study_id, patient_id, now - model.window_length * INTERVAL, now, model.window_length)
            for study_id, patient_id, _, model in with_model
        ]
        responses = self.data_source_repository.search_data_batch(queries) if queries else []

        records = []
        for (study_id, patient_id, model_name, model), response in zip(with_model, responses, strict=True):
            readings = latest_readings(response.data, model.window_length)
            if readings is None:
                continue
            try:
                value = model.predict(readings)
            except ValueError as reason:
                logger.warning("Un paciente se queda sin predicción nueva: %s", reason)
                continue
            predicted_at = now + timedelta(minutes=model.minutes_ahead)
            records.append(AnalyticRecord(study_id, patient_id, value, model_name, predicted_at))
        if not records:
            return []

        saved_records = self.analytics_repository.save_batch(records)
        for saved in saved_records:
            self.analytic_publisher.publish(saved)
        return saved_records

    def _find_models(self, patients):
        """Los pacientes que tienen modelo, cada uno con el suyo."""
        found = []
        for position, (study_id, patient_id) in enumerate(patients):
            try:
                chosen = self.model_selector.find_model(patient_id)
            except ModelSelectorUnavailable as reason:
                # Tampoco contestaría por los demás. No se elige otro modelo ni se reintenta: se prueba con su
                # próxima lectura. El aviso dice cuántos son, no quiénes.
                missing = len(patients) - position
                logger.warning("El selector no contesta (%s): %s pacientes sin predicción nueva", reason, missing)
                break
            if chosen is not None:
                found.append((study_id, patient_id, *chosen))
        return found


def latest_readings(records: list[GlucoseRecord], count: int) -> list[float] | None:
    """Las últimas lecturas, de la más antigua a la más reciente, o None si no hay bastantes o falta una en medio."""
    complete = [record for record in records if record.glucose_value is not None]
    latest = sorted(complete, key=lambda record: record.measured_at_rounded)[-count:]
    # Los modelos se entrenaron con lecturas seguidas: si falta una, predecirían mal sin avisar.
    steps = {newer.measured_at_rounded - older.measured_at_rounded for older, newer in pairwise(latest)}
    if len(latest) < count or steps - {INTERVAL}:
        return None
    return [record.glucose_value for record in latest]
