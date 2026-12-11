CREATE EXTENSION IF NOT EXISTS timescaledb;

CREATE TABLE IF NOT EXISTS processed_glucose (
    id UUID NOT NULL DEFAULT gen_random_uuid(),
    patient_id UUID NOT NULL,
    study_id UUID NOT NULL,
    glucose_value DOUBLE PRECISION NOT NULL,
    unit TEXT, -- TFM (US #2, tarea #4): unidad OmH (mg/dL o mmol/L)
    measured_at TIMESTAMPTZ NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- TFM (US #2, tarea #4): para bases ya creadas. Las filas anteriores quedan con unit = NULL (no se inventa).
ALTER TABLE processed_glucose ADD COLUMN IF NOT EXISTS unit TEXT;

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint WHERE conname = 'pk_processed_glucose'
    ) THEN
        ALTER TABLE processed_glucose
            ADD CONSTRAINT pk_processed_glucose
            PRIMARY KEY (id, measured_at);
    END IF;
END
$$;

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint WHERE conname = 'uq_processed_glucose_natural'
    ) THEN
        ALTER TABLE processed_glucose
            ADD CONSTRAINT uq_processed_glucose_natural
            UNIQUE (patient_id, study_id, measured_at);
    END IF;
END
$$;

SELECT create_hypertable('processed_glucose', 'measured_at', if_not_exists => TRUE);

CREATE INDEX IF NOT EXISTS idx_processed_glucose_patient_study
    ON processed_glucose (patient_id, study_id, measured_at DESC);
