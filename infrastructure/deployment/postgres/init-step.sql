CREATE EXTENSION IF NOT EXISTS timescaledb;

CREATE TABLE IF NOT EXISTS processed_step (
    id SERIAL,
    patient_id VARCHAR(255) NOT NULL,
    study_id VARCHAR(255) NOT NULL,
    step_count INTEGER NOT NULL,
    measured_at TIMESTAMPTZ NOT NULL,
    processed_at TIMESTAMPTZ NOT NULL
);

ALTER TABLE processed_step 
ADD CONSTRAINT pk_processed_step 
PRIMARY KEY (id, measured_at);

SELECT create_hypertable('processed_step', 'measured_at', if_not_exists => TRUE);

CREATE INDEX IF NOT EXISTS idx_processed_step_patient_study 
    ON processed_step (patient_id, study_id, measured_at DESC);