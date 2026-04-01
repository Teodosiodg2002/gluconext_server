
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class DataSearchRequest(BaseModel):

    patient_id: str = Field(..., alias="patientId")
    study_id: str = Field(..., alias="studyId")
    start_date: datetime = Field(..., alias="startDate")
    end_date: datetime = Field(..., alias="endDate")
    include_glucose: bool = Field(True, alias="includeGlucose")
    include_activity: bool = Field(False, alias="includeActivity")
    include_sleep: bool = Field(False, alias="includeSleep")
    model_config = ConfigDict(populate_by_name=True)

    def to_api_payload(self) -> dict:
        """Convierte a snake_case para enviar; la API Java suele usar camelCase."""
        return {
            "patientId": self.patient_id,
            "studyId": self.study_id,
            "startDate": self.start_date.isoformat(),
            "endDate": self.end_date.isoformat(),
            "includeGlucose": self.include_glucose,
            "includeActivity": self.include_activity,
            "includeSleep": self.include_sleep,
        }
