"""Evento de medición del pipeline CARP (extract/mappers): wire format hacia Rabbit."""

from dataclasses import dataclass, field
from typing import Any, Literal


@dataclass(frozen=True)
class MeasurementEvent:
    metric_code: str
    patient_id: str
    study_id: str
    measured_at: Any
    source_id: int
    event_id: str
    payload: dict[str, Any]
    event_type: Literal["MEASUREMENT_RECORDED"] = field(default="MEASUREMENT_RECORDED", init=False)
