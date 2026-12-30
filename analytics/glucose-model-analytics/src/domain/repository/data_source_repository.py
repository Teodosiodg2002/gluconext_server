# TFM (US #7, tarea #11): como en glucose-weight-linear-analytics, sin la consulta suelta, que aquí no se usa.
from abc import ABC, abstractmethod

from domain.model.data_search_query import DataSearchQuery
from infrastructure.adapter.out.dto.data_search_response import DataSearchResponse


class IDataSourceRepository(ABC):
    @abstractmethod
    def search_data_batch(self, queries: list[DataSearchQuery]) -> list[DataSearchResponse]:
        pass  # pragma: no cover
