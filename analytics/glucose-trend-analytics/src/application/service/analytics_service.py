import datetime
import logging

from application.dto.processed_glucose_message_dto import ProcessedGlucoseMessageDto
from application.service.analytic_event_publisher_service import (
    IAnalyticEventPublisherService,
)
from domain.model.criteria import Criteria
from domain.model.analytic_record import AnalyticRecord
from domain.model.data_search_query import DataSearchQuery
from domain.repository.analytics_repository import IAnalyticsRepository
from domain.repository.data_source_repository import IDataSourceRepository
from infrastructure.adapter.out.dto.data_search_response import DataSearchResponse

logger = logging.getLogger(__name__)


class AnalyticsService:
    def __init__(
        self,
        data_source_repository: IDataSourceRepository,
        analytics_repository: IAnalyticsRepository,
        analytic_publisher: IAnalyticEventPublisherService,
    ):
        self.data_source_repository = data_source_repository
        self.analytics_repository = analytics_repository
        self.analytic_publisher = analytic_publisher

    def get_analytics_data(self, criteria: Criteria) -> list[AnalyticRecord]:
        return self.analytics_repository.fetch(criteria)

    def predict_value(self, message: ProcessedGlucoseMessageDto):
        saved = self.predict_values_batch([message])
        return saved[0] if saved else None

    def predict_values_batch(
        self, messages: list[ProcessedGlucoseMessageDto]
    ) -> list[AnalyticRecord]:
        if not messages:
            return []

        current_date = datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None)
        previous_date = current_date - datetime.timedelta(hours=2)
        queries = [
            DataSearchQuery(
                study_id=message.study_id,
                patient_id=message.patient_id,
                start_date=previous_date,
                end_date=current_date,
            )
            for message in messages
        ]
        responses = self.data_source_repository.search_data_batch(queries)

        records_to_save: list[AnalyticRecord] = []
        for message, response in zip(messages, responses, strict=True):
            record = self._build_trend_record(message, response)
            if record is not None:
                records_to_save.append(record)

        if not records_to_save:
            return []

        saved_records = self.analytics_repository.save_batch(records_to_save)
        for record in saved_records:
            self.analytic_publisher.publish(record)
        return saved_records

    def _build_trend_record(
        self,
        message: ProcessedGlucoseMessageDto,
        response: DataSearchResponse,
    ) -> AnalyticRecord | None:
        num_records = len(response.data)
        if num_records < 2:
            logger.debug(
                "Trend: not published (requires 2 readings in a 30 minutes window; got %s). "
                "study_id=%s patient_id=%s",
                num_records,
                message.study_id,
                message.patient_id,
            )
            return None

        response.data.sort(
            key=lambda x: getattr(x, "measured_at_rounded", None) or x.measured_at
        )
        response.data = response.data[-2:]

        difference = response.data[1].glucose_value - response.data[0].glucose_value

        if difference > 35:
            trend = "big_up"
        elif difference < -35:
            trend = "big_down"
        elif difference > 5:
            trend = "up"
        elif difference < -5:
            trend = "down"
        else:
            trend = "stable"

        return AnalyticRecord(message.study_id, message.patient_id, trend)

    def save_analytic(self, record: AnalyticRecord):
        return self.analytics_repository.save(record)
