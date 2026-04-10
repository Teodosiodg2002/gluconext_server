CREATE EXTENSION IF NOT EXISTS timescaledb;

CREATE TABLE IF NOT EXISTS analytics (
    id UUID NOT NULL DEFAULT gen_random_uuid(),
    patient_id UUID NOT NULL,
    study_id UUID NOT NULL,
    predicted_value DOUBLE PRECISION NOT NULL,
    predicted_at TIMESTAMPTZ NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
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
