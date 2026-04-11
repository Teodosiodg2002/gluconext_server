from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field
from domain.model.glucose_record import GlucoseRecord

class ComposedDataResponse(BaseModel):
    glucose_data: list[GlucoseRecord] = Field(default_factory=list, alias="glucoseData")
    measured_at_rounded: datetime | None = Field(None, alias="measuredAtRounded")
    model_config = ConfigDict(populate_by_name=True)

    @classmethod
    def from_api_response(cls, data: dict) -> "ComposedDataResponse":
        inner = data.get("data")
        raw = inner.get("glucose_rounded")
        records = [
            GlucoseRecord(**r) if isinstance(r, dict) else GlucoseRecord(glucose_value=r)
            for r in raw
        ]
        return cls(glucose_data=records)
