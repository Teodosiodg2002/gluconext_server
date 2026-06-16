from pydantic import BaseModel

from infrastructure.adapter.entry.dto.glucose_search_request import GlucoseSearchRequest


class GlucoseBatchSearchRequest(BaseModel):
    queries: list[GlucoseSearchRequest]
