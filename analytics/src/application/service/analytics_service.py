import datetime

from domain.model.criteria import Criteria
from domain.model.analytic_record import AnalyticRecord
from domain.repository.analytics_repository import IAnalyticsRepository
from domain.repository.analytic_publisher import IAnalyticPublisher
from domain.repository.data_source_repository import IDataSourceRepository


class AnalyticsService:
    def __init__(
        self,
        data_source_repository: IDataSourceRepository,
        analytics_repository: IAnalyticsRepository,
        analytic_publisher: IAnalyticPublisher,
    ):
        self.data_source_repository = data_source_repository
        self.analytics_repository = analytics_repository
        self.analytic_publisher = analytic_publisher

    def get_analytics_data(self, criteria: Criteria) -> list[AnalyticRecord]:
        return self.analytics_repository.fetch(criteria)
        
    def predict_value(self, study_id: str, pacient_id: str, start_date: datetime, end_date: datetime):
        data = self.data_source_repository.search_data(study_id, pacient_id, start_date, end_date)

        num_records = len(data.glucose_data);
        if num_records < 8:
            return None

        sum = 0
        for record in data.glucose_data:
            sum += record.glucose_value

        value = sum / num_records

        record = AnalyticRecord(
            study_id,
            pacient_id,
            value,
            datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None),
        )
        saved = self.save_analytic(record)

        if saved is not None:
            self.analytic_publisher.publish(saved)
            return saved

        return None
    
    def save_analytic(self, record: AnalyticRecord):
        return self.analytics_repository.save(record)