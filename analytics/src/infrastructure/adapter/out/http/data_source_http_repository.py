import datetime
import logging
from typing import Any

import httpx

from infrastructure.adapter.out.dto.data_search_response import ComposedDataResponse
from infrastructure.adapter.out.dto.data_search_request import DataSearchRequest
from domain.repository.data_source_repository import IDataSourceRepository
from infrastructure.adapter.config.http_settings import HttpApiSettings

logger = logging.getLogger(__name__)


class DataSourceHttpRepository(IDataSourceRepository):
    def __init__(self, settings: HttpApiSettings | None = None):
        self._settings = settings or HttpApiSettings()
        self._client: httpx.Client | None = None

    def _get_client(self) -> httpx.Client:
        if self._client is None or self._client.is_closed:
            self._client = httpx.Client(
                base_url=self._settings.api_base_url.rstrip("/"),
                timeout=self._settings.api_timeout_seconds,
            )
        return self._client

    def search_data(self, study_id: str, pacient_id: str, start_date: datetime.datetime, end_date: datetime.datetime) -> ComposedDataResponse:
        request = DataSearchRequest(
            patient_id=pacient_id,
            study_id=study_id,
            start_date=start_date,
            end_date=end_date,
            data_types=["glucose"],
        )
        try:
            response = self._get_client().post(
                "/api/data-queries",
                json=request.to_api_payload(),
            )
            response.raise_for_status()
            return ComposedDataResponse.from_api_response(response.json())
        except httpx.HTTPStatusError as e:
            logger.error("Error HTTP en búsqueda: %s - %s", e.response.status_code, e.response.text)
            raise
        except httpx.RequestError as e:
            logger.error("Error de conexión con la API: %s", e)
            raise

    def close(self) -> None:
        if self._client and not self._client.is_closed:
            self._client.close()
