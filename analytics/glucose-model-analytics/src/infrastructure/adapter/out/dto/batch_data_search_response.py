# TFM (US #7, tarea #11): copia de glucose-weight-linear-analytics, sin cambios.
from infrastructure.adapter.out.dto.data_search_response import DataSearchResponse


class BatchDataSearchResponse:
    def __init__(self, results: list[DataSearchResponse]):
        self.results = results

    @classmethod
    def from_response(cls, payload: dict) -> "BatchDataSearchResponse":
        results = [
            DataSearchResponse.from_response(item)
            for item in payload.get("results", [])
        ]
        return cls(results)
