from pydantic import BaseModel, ConfigDict, Field
from domain.model.glucose_record import GlucoseRecord

class ComposedDataResponse(BaseModel):
    glucose_data: list[GlucoseRecord] = Field(default_factory=list, alias="glucoseData")
    model_config = ConfigDict(populate_by_name=True)

    @classmethod
    def from_api_response(cls, data: dict) -> "ComposedDataResponse":
        """Parsea la respuesta en camelCase (glucoseData) de la API Java."""
        records = [
            GlucoseRecord(**r) if isinstance(r, dict) else GlucoseRecord(glucose_value=r)
            for r in data.get("glucoseData", data.get("glucose_data", []))
        ]
        return cls(glucose_data=records)
