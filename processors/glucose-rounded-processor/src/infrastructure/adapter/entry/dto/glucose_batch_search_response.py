from pydantic import BaseModel

from infrastructure.adapter.entry.dto.glucose_response import GlucoseResponse


class GlucoseBatchSearchResponse(BaseModel):
    results: list[list[GlucoseResponse]]
