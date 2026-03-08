from abc import ABC, abstractmethod
import datetime

class IDataSourceRepository(ABC):
    @abstractmethod
    def get_data(self, study_id: str, pacient_id: str, start_date: datetime, end_date: datetime) -> None:
        pass