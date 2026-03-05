from datetime import datetime


import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()

class ProcessedGlucoseRounded(Base):
    __tablename__ = "processed_glucose_rounded"
    id = Column(Integer, primary_key=True)
    patient_id = Column(String)
    study_id = Column(String)
    glucose_value = Column(Float)
    measured_at = Column(DateTime)
    measured_at_rounded = Column(DateTime)
    processed_at = Column(DateTime, default=datetime.datetime.now(datetime.timezone.utc))

    def __repr__(self):
        return f"ProcessedGlucoseRounded(id={self.id}, patient_id={self.patient_id}, study_id={self.study_id}, glucose_value={self.glucose_value}, measured_at={self.measured_at}, measured_at_rounded={self.measured_at_rounded}, processed_at={self.processed_at})"