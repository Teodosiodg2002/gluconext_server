CREATE EXTENSION IF NOT EXISTS timescaledb;

CREATE TABLE IF NOT EXISTS analytics (
    id SERIAL,
    patient_id VARCHAR(255) NOT NULL,
    study_id VARCHAR(255) NOT NULL,
    predicted_value DOUBLE PRECISION NOT NULL,
    processed_at TIMESTAMPTZ NOT NULL,
    predicted_at TIMESTAMPTZ NOT NULL
);

ALTER TABLE analytics 
ADD CONSTRAINT pk_analytics 
PRIMARY KEY (id, predicted_at);

ALTER TABLE analytics 
ADD CONSTRAINT uq_analytics 
UNIQUE (patient_id, study_id, predicted_at);

SELECT create_hypertable('analytics', 'predicted_at', if_not_exists => TRUE);

CREATE INDEX IF NOT EXISTS idx_analytics 
    ON analytics (patient_id, study_id, predicted_at DESC);