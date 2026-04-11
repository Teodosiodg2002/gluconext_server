CREATE EXTENSION IF NOT EXISTS timescaledb;

CREATE TABLE IF NOT EXISTS glucose_weight_linear_analytics (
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
        SELECT 1 FROM pg_constraint WHERE conname = 'pk_glucose_weight_linear_analytics'
    ) THEN
        ALTER TABLE glucose_weight_linear_analytics
            ADD CONSTRAINT pk_glucose_weight_linear_analytics
            PRIMARY KEY (id, predicted_at);
    END IF;
END
$$;

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint WHERE conname = 'uq_glucose_weight_linear_analytics'
    ) THEN
        ALTER TABLE glucose_weight_linear_analytics
            ADD CONSTRAINT uq_glucose_weight_linear_analytics
            UNIQUE (patient_id, study_id, predicted_at);
    END IF;
END
$$;

SELECT create_hypertable('glucose_weight_linear_analytics', 'predicted_at', if_not_exists => TRUE);

CREATE INDEX IF NOT EXISTS idx_glucose_weight_linear_analytics
    ON glucose_weight_linear_analytics (patient_id, study_id, predicted_at DESC);
