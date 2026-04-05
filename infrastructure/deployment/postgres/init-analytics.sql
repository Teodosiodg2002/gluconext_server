CREATE EXTENSION IF NOT EXISTS timescaledb;

CREATE TABLE IF NOT EXISTS analytics (
    id UUID NOT NULL DEFAULT gen_random_uuid(),
    patient_id VARCHAR(255) NOT NULL,
    study_id VARCHAR(255) NOT NULL,
    predicted_value DOUBLE PRECISION NOT NULL,
    processed_at TIMESTAMP NOT NULL,
    predicted_at TIMESTAMP NOT NULL
);

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint WHERE conname = 'pk_analytics'
    ) THEN
        ALTER TABLE analytics
            ADD CONSTRAINT pk_analytics
            PRIMARY KEY (id, predicted_at);
    END IF;
END
$$;

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint WHERE conname = 'uq_analytics'
    ) THEN
        ALTER TABLE analytics
            ADD CONSTRAINT uq_analytics
            UNIQUE (patient_id, study_id, predicted_at);
    END IF;
END
$$;

SELECT create_hypertable('analytics', 'predicted_at', if_not_exists => TRUE);

CREATE INDEX IF NOT EXISTS idx_analytics
    ON analytics (patient_id, study_id, predicted_at DESC);
