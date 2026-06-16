from abc import ABC, abstractmethod
import datetime

from domain.model.data_search_query import DataSearchQuery
from infrastructure.adapter.out.dto.data_search_response import DataSearchResponse


class IDataSourceRepository(ABC):
    @abstractmethod
    def search_data(
        self,
        study_id: str,
        pacient_id: str,
        start_date: datetime.datetime,
        end_date: datetime.datetime,
    ) -> DataSearchResponse:
        pass  # pragma: no cover

    @abstractmethod
    def search_data_batch(
        self, queries: list[DataSearchQuery]
    ) -> list[DataSearchResponse]:
        pass  # pragma: no cover
