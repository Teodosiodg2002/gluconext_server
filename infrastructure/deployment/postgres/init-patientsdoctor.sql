-- Esquema patient-doctor (relación asignación paciente–médico–estudio).
CREATE TABLE IF NOT EXISTS patient_doctor (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    patient_id UUID NOT NULL,
    doctor_id UUID NOT NULL,
    study_id UUID NOT NULL,
    study_name TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    CONSTRAINT uq_patient_doctor_natural UNIQUE (patient_id, doctor_id, study_id)
);

CREATE INDEX IF NOT EXISTS idx_patient_doctor_doctor_id ON patient_doctor (doctor_id);
