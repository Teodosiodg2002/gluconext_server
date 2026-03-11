from pydantic import BaseModel, ConfigDict, Field


class GlucoseRecord(BaseModel):
    glucose_value: int | float | None = Field(None, alias="glucoseValue")
    model_config = ConfigDict(extra="allow", populate_by_name=True)