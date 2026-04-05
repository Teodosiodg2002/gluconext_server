-- Esquema patient-doctor (relación asignación paciente–médico–estudio).
CREATE TABLE IF NOT EXISTS patient_doctor (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    patient_id VARCHAR(36) NOT NULL,
    doctor_id VARCHAR(36) NOT NULL,
    study_id VARCHAR(36) NOT NULL,
    study_name VARCHAR(255) NOT NULL,
    created_at TIMESTAMP NOT NULL,
    updated_at TIMESTAMP NOT NULL,
    CONSTRAINT uq_patient_doctor_natural UNIQUE (patient_id, doctor_id, study_id)
);

CREATE INDEX IF NOT EXISTS idx_patient_doctor_doctor_id ON patient_doctor (doctor_id);
