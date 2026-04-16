from datetime import datetime, timezone
from pydantic import BaseModel, ConfigDict, field_validator


class GlucoseRecord(BaseModel):
    glucose_value: int | float | None 
    measured_at_rounded: datetime | None = None
    model_config = ConfigDict(extra="allow")

    @field_validator("measured_at_rounded", mode="before")
    @classmethod
    def _from_ms_epoch(cls, value: int | float | datetime | None):
        if value is None:
            return None
        if isinstance(value, (int, float)):
            return datetime.fromtimestamp(value / 1000, tz=timezone.utc).replace(tzinfo=None)
        return value