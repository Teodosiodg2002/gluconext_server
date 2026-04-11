from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field
from domain.model.glucose_record import GlucoseRecord

class ComposedDataResponse(BaseModel):
    glucose_data: list[GlucoseRecord] = Field(default_factory=list, alias="glucoseData")
    measured_at_rounded: datetime | None = Field(None, alias="measuredAtRounded")
    model_config = ConfigDict(populate_by_name=True)

    @classmethod
    def from_api_response(cls, data: dict) -> "ComposedDataResponse":
        """ComposeDataResponse Java: {\"data\": {\"glucose\": [...]}}."""
        inner = data.get("data") or {}
        raw = (
            inner.get("glucose")
            or inner.get("glucoseData")
            or data.get("glucoseData")
            or data.get("glucose_data")
            or []
        )
        records = [
            GlucoseRecord(**r) if isinstance(r, dict) else GlucoseRecord(glucose_value=r)
            for r in raw
        ]
        return cls(glucose_data=records)
