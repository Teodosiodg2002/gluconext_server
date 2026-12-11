from uuid import UUID

from pydantic import BaseModel


class GlucoseResponse(BaseModel):
    id: UUID
    patient_id: str
    study_id: str
    glucose_value: float
    unit: str | None  # TFM (US #2, tarea #4): null en filas anteriores a la US #2 (no se inventa)
    measured_at: int
    data_type: str