from pydantic import BaseModel


class TemplateMetricMessageDto(BaseModel):
    """
    Ajusta `measure_value` al nombre del campo en el JSON del mirroring.
    timestamp en milisegundos (mismo convenio que glucose/step).
    """

    patient_id: str
    study_id: str
    measure_value: float
    timestamp: int
