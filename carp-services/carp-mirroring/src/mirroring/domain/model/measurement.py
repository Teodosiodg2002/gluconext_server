from dataclasses import dataclass, field
from typing import Any, Literal

@dataclass(frozen=True)
class Measurement:
    source_id: int
    data_type: str
    patient_id: str
    study_id: str
    measured_at: Any
    data: dict[str, Any]
