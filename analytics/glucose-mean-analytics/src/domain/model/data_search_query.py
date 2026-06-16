import datetime
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class DataSearchQuery:
    study_id: str
    patient_id: str
    start_date: datetime.datetime
    end_date: datetime.datetime
