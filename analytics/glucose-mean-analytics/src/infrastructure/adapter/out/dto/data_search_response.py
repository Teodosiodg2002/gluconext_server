from pydantic import BaseModel, ConfigDict, Field
from domain.model.glucose_record import GlucoseRecord

class DataSearchResponse(BaseModel):
    data: list[GlucoseRecord] = Field(default_factory=list)
    model_config = ConfigDict(populate_by_name=True)

    @classmethod
    def from_response(cls, data: dict) -> "DataSearchResponse":
        return cls(**data)