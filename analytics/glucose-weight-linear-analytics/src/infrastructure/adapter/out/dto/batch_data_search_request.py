from pydantic import BaseModel, Field

from infrastructure.adapter.out.dto.data_search_request import DataSearchRequest


class BatchDataSearchRequest(BaseModel):
    queries: list[DataSearchRequest] = Field(default_factory=list)

    def to_api_payload(self) -> dict:
        return {"queries": [query.to_api_payload() for query in self.queries]}
