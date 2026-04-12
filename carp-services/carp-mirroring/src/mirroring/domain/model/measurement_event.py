from dataclasses import dataclass, field
from typing import Literal
from mirroring.domain.model.measurement import Measurement

@dataclass(frozen=True)
class MeasurementEvent: 
    source_id: int
    measurement: Measurement
    event_type: Literal["MEASUREMENT_RECORDED"] = field(default="MEASUREMENT_RECORDED", init=False)
