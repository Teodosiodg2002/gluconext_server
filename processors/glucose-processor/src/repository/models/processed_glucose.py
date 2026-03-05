from sqlalchemy import Column, Integer, String, Float, DateTime
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()

class ProcessedGlucose(Base):
    __tablename__ = "processed_glucose"
    id = Column(Integer, primary_key=True)
    patient_id = Column(String)
    study_id = Column(String)
    glucose_value = Column(Float)
    measured_at = Column(DateTime)
    processed_at = Column(DateTime)

    def __repr__(self):
        return f"ProcessedGlucose(id={self.id}, patient_id={self.patient_id}, study_id={self.study_id}, glucose_value={self.glucose_value}, measured_at={self.measured_at})"