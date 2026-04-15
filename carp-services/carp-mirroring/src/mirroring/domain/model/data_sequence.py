from dataclasses import dataclass
from datetime import datetime
from typing import Any

@dataclass(frozen=True)
class DataSequence:
    sequence_id: int
    patient_id: str
    study_id: str
    created_at: datetime
    snapshot: dict[str, Any]
