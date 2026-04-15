from typing import Any
from pydantic import BaseModel


class StepMessageDto(BaseModel):
    patient_id: str
    study_id: str
    measured_at: int
    source_id: int
    event_id: str
    payload: dict[str, Any]