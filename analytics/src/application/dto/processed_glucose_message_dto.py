from pydantic import BaseModel

class ProcessedGlucoseMessageDto(BaseModel):
    patient_id: str
    study_id: str