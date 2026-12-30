# TFM (US #7, tarea #11): copia de glucose-weight-linear-analytics, sin cambios.
from pydantic import BaseModel

class ProcessedGlucoseMessageDto(BaseModel):
    patient_id: str
    study_id: str
