# TFM (US #7, tarea #11): copia de glucose-weight-linear-analytics, sin cambios.
from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field


class GlucoseRecord(BaseModel):
    glucose_value: float | None = Field(None, alias="glucoseValue")
    measured_at_rounded: datetime | None = Field(None, alias="measuredAtRounded")
    model_config = ConfigDict(extra="allow", populate_by_name=True)
