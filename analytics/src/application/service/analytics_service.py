import datetime
import random

from domain.repository.analytics_repository import IAnalyticsRepository
from domain.repository.data_source_repository import IDataSourceRepository

class AnalyticsService:
    def __init__(self, data_source_repository: IDataSourceRepository):
        self.data_source_repository = data_source_repository

    def predict_value(self, study_id: str, pacient_id: str, start_date: datetime, end_date: datetime, glucose_value: float):
        data = self.data_source_repository.get_data(study_id, pacient_id, start_date, end_date)



        # random value between 0 and 10
        desv = random.randint(0, 10)
        up = random.randint(0, 1)

        if up == 1:
            value = glucose_value + desv
        else:
            value = glucose_value - desv

        return value
        