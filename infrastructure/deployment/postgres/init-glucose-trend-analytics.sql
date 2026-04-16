CREATE EXTENSION IF NOT EXISTS timescaledb;

CREATE TABLE IF NOT EXISTS glucose_trend_analytics (
    id UUID NOT NULL DEFAULT gen_random_uuid(),
    patient_id UUID NOT NULL,
    study_id UUID NOT NULL,
    trend TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint WHERE conname = 'pk_glucose_trend_analytics'
    ) THEN
        ALTER TABLE glucose_trend_analytics
            ADD CONSTRAINT pk_glucose_trend_analytics
            PRIMARY KEY (id, created_at);
    END IF;
END
$$;

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint WHERE conname = 'uq_glucose_trend_analytics'
    ) THEN
        ALTER TABLE glucose_trend_analytics
            ADD CONSTRAINT uq_glucose_trend_analytics
            UNIQUE (patient_id, study_id, created_at);
    END IF;
END
$$;

SELECT create_hypertable('glucose_trend_analytics', 'created_at', if_not_exists => TRUE);

CREATE INDEX IF NOT EXISTS idx_glucose_trend_analytics
    ON glucose_trend_analytics (patient_id, study_id, created_at DESC);
