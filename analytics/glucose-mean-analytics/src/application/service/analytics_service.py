import datetime
import logging

from application.dto.processed_glucose_message_dto import ProcessedGlucoseMessageDto
from application.service.analytic_event_publisher_service import (
    IAnalyticEventPublisherService,
)
from domain.model.criteria import Criteria
from domain.model.analytic_record import AnalyticRecord
from domain.repository.analytics_repository import IAnalyticsRepository
from domain.repository.data_source_repository import IDataSourceRepository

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
        current_date = datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None)
        previous_date = current_date - datetime.timedelta(hours=2)

        response = self.data_source_repository.search_data(
            message.study_id,
            message.patient_id,
            previous_date,
            current_date,
        )

        num_records = len(response.data)
        if num_records < 8:
            logger.debug(
                "Mean: not published (requires 8 readings in a 2h window; got %s). "
                "study_id=%s patient_id=%s",
                num_records,
                message.study_id,
                message.patient_id,
            )
            return None

        response.data.sort(key=lambda x: x.measured_at_rounded)
        response.data = response.data[-8:]

        value = sum(record.glucose_value for record in response.data) / len(response.data)

        record = AnalyticRecord(
            message.study_id,
            message.patient_id,
            value,
            datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None)
            + datetime.timedelta(minutes=30),
        )
        saved = self.save_analytic(record)

        if saved is not None:
            self.analytic_publisher.publish(saved)
            return saved

        return None

    def save_analytic(self, record: AnalyticRecord):
        return self.analytics_repository.save(record)