CREATE EXTENSION IF NOT EXISTS timescaledb;

CREATE TABLE IF NOT EXISTS processed_glucose_rounded (
    id UUID NOT NULL DEFAULT gen_random_uuid(),
    patient_id UUID NOT NULL,
    study_id UUID NOT NULL,
    glucose_value DOUBLE PRECISION NOT NULL,
    measured_at TIMESTAMPTZ NOT NULL,
    measured_at_rounded TIMESTAMPTZ NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint WHERE conname = 'pk_processed_glucose_rounded'
    ) THEN
        ALTER TABLE processed_glucose_rounded
            ADD CONSTRAINT pk_processed_glucose_rounded
            PRIMARY KEY (id, measured_at_rounded);
    END IF;
END
$$;

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint WHERE conname = 'uq_processed_glucose_patient_study_rounded'
    ) THEN
        ALTER TABLE processed_glucose_rounded
            ADD CONSTRAINT uq_processed_glucose_patient_study_rounded
            UNIQUE (patient_id, study_id, measured_at_rounded);
    END IF;
END
$$;

SELECT create_hypertable('processed_glucose_rounded', 'measured_at_rounded', if_not_exists => TRUE);

CREATE INDEX IF NOT EXISTS idx_processed_glucose_patient_study
    ON processed_glucose_rounded (patient_id, study_id, measured_at_rounded DESC);
