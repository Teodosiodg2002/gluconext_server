# TFM (US #7, tarea #11): como en glucose-weight-linear-analytics, y además cuántas lecturas se piden.
import datetime
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class DataSearchQuery:
    study_id: str
    patient_id: str
    start_date: datetime.datetime
    end_date: datetime.datetime
    limit: int
