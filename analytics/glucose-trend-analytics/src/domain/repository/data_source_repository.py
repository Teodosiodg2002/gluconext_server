from abc import ABC, abstractmethod
import datetime

from infrastructure.adapter.out.dto.data_search_response import DataSearchResponse

class IDataSourceRepository(ABC):
    @abstractmethod
    def search_data(self, study_id: str, pacient_id: str, start_date: datetime, end_date: datetime) -> DataSearchResponse:
        pass  # pragma: no cover