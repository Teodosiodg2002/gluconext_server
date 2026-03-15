from pydantic import BaseModel


class RecommendationSearchRequest(BaseModel):
    studyId: str
    patientId: str
