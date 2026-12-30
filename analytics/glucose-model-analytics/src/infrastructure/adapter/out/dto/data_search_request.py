# TFM (US #7, tarea #11): copia de glucose-weight-linear-analytics, sin cambios.

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class DataSearchRequest(BaseModel):
    patient_id: str = Field(..., alias="patientId")
    study_id: str = Field(..., alias="studyId")
    start_date: datetime = Field(..., alias="startDate")
    end_date: datetime = Field(..., alias="endDate")
    data_types: list[str] = Field(
        default_factory=lambda: ["glucose_rounded"],
        alias="dataTypes",
    )
    limit: int | None = Field(default=8, alias="limit")
    model_config = ConfigDict(populate_by_name=True)

    def to_api_payload(self) -> dict:
        payload = {
            "patientId": self.patient_id,
            "studyId": self.study_id,
            "startDate": self.start_date.isoformat(),
            "endDate": self.end_date.isoformat(),
            "dataTypes": self.data_types,
        }
        if self.limit is not None:
            payload["limit"] = self.limit
        return payload
