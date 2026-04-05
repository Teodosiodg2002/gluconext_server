CREATE EXTENSION IF NOT EXISTS timescaledb;

CREATE TABLE IF NOT EXISTS processed_step (
    id UUID NOT NULL DEFAULT gen_random_uuid(),
    patient_id VARCHAR(255) NOT NULL,
    study_id VARCHAR(255) NOT NULL,
    step_count INTEGER NOT NULL,
    measured_at TIMESTAMP NOT NULL,
    processed_at TIMESTAMP NOT NULL
);

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint WHERE conname = 'pk_processed_step'
    ) THEN
        ALTER TABLE processed_step
            ADD CONSTRAINT pk_processed_step
            PRIMARY KEY (id, measured_at);
    END IF;
END
$$;

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint WHERE conname = 'uq_processed_step_natural'
    ) THEN
        ALTER TABLE processed_step
            ADD CONSTRAINT uq_processed_step_natural
            UNIQUE (patient_id, study_id, measured_at);
    END IF;
END
$$;

SELECT create_hypertable('processed_step', 'measured_at', if_not_exists => TRUE);

CREATE INDEX IF NOT EXISTS idx_processed_step_patient_study
    ON processed_step (patient_id, study_id, measured_at DESC);
