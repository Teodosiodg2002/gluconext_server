import datetime
import logging

import httpx

from domain.model.data_search_query import DataSearchQuery
from domain.repository.data_source_repository import IDataSourceRepository
from infrastructure.adapter.out.config.http_config import HttpApiConfig
from infrastructure.adapter.out.dto.batch_data_search_request import BatchDataSearchRequest
from infrastructure.adapter.out.dto.batch_data_search_response import BatchDataSearchResponse
from infrastructure.adapter.out.dto.data_search_request import DataSearchRequest
from infrastructure.adapter.out.dto.data_search_response import DataSearchResponse

logger = logging.getLogger(__name__)


class DataSourceHttpRepository(IDataSourceRepository):
    def __init__(self, config: HttpApiConfig | None = None):
        self._config = config or HttpApiConfig()
        self._client: httpx.Client | None = None

    def _get_client(self) -> httpx.Client:
        if self._client is None or self._client.is_closed:
            self._client = httpx.Client(
                base_url=self._config.api_base_url.rstrip("/"),
                timeout=self._config.api_timeout_seconds,
            )
        return self._client

    def search_data(
        self,
        study_id: str,
        pacient_id: str,
        start_date: datetime.datetime,
        end_date: datetime.datetime,
    ) -> DataSearchResponse:
        return self.search_data_batch(
            [
                DataSearchQuery(
                    study_id=study_id,
                    patient_id=pacient_id,
                    start_date=start_date,
                    end_date=end_date,
                )
            ]
        )[0]

    def search_data_batch(
        self, queries: list[DataSearchQuery]
    ) -> list[DataSearchResponse]:
        if not queries:
            return []

        if len(queries) == 1:
            return [self._search_single(queries[0])]

        results: list[DataSearchResponse] = []
        chunk_size = max(1, self._config.data_queries_batch_max_size)
        for offset in range(0, len(queries), chunk_size):
            chunk = queries[offset : offset + chunk_size]
            results.extend(self._search_batch_chunk(chunk, data_types=["glucose_rounded"]))
        return results

    def _search_batch_chunk(
        self, queries: list[DataSearchQuery], data_types: list[str]
    ) -> list[DataSearchResponse]:
        request = BatchDataSearchRequest(
            queries=[
                DataSearchRequest(
                    patient_id=query.patient_id,
                    study_id=query.study_id,
                    start_date=query.start_date,
                    end_date=query.end_date,
                    data_types=data_types,
                )
                for query in queries
            ]
        )
        try:
            response = self._get_client().post(
                "/api/data-queries/batch",
                json=request.to_api_payload(),
                timeout=self._config.api_batch_timeout_seconds,
            )
            response.raise_for_status()
            return BatchDataSearchResponse.from_response(response.json()).results
        except httpx.HTTPStatusError as e:
            logger.error(
                "HTTP error while searching batch data: %s - %s",
                e.response.status_code,
                e.response.text,
            )
            raise
        except httpx.RequestError as e:
            logger.error("API connection error: %s", e)
            raise

    def _search_single(self, query: DataSearchQuery) -> DataSearchResponse:
        request = DataSearchRequest(
            patient_id=query.patient_id,
            study_id=query.study_id,
            start_date=query.start_date,
            end_date=query.end_date,
            data_types=["glucose_rounded"],
        )
        try:
            response = self._get_client().post(
                "/api/data-queries",
                json=request.to_api_payload(),
            )
            response.raise_for_status()
            return DataSearchResponse.from_response(response.json())
        except httpx.HTTPStatusError as e:
            logger.error(
                "HTTP error while searching data: %s - %s",
                e.response.status_code,
                e.response.text,
            )
            raise
        except httpx.RequestError as e:
            logger.error("API connection error: %s", e)
            raise

    def close(self) -> None:
        if self._client and not self._client.is_closed:
            self._client.close()
