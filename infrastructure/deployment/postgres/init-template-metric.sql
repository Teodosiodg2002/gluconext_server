-- Hypertable de la plantilla template-processor (`processed_template_metric`).
-- Monta este script en el contenedor Timescale del processor que derives del template
-- (igual que init-glucose.sql en glucose-processor). Copia y renombra si cambias la tabla.

CREATE EXTENSION IF NOT EXISTS timescaledb;

CREATE TABLE IF NOT EXISTS processed_template_metric (
    id UUID NOT NULL DEFAULT gen_random_uuid(),
    patient_id UUID NOT NULL,
    study_id UUID NOT NULL,
    measure_value DOUBLE PRECISION NOT NULL,
    measured_at TIMESTAMPTZ NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint WHERE conname = 'pk_processed_template_metric'
    ) THEN
        ALTER TABLE processed_template_metric
            ADD CONSTRAINT pk_processed_template_metric
            PRIMARY KEY (id, measured_at);
    END IF;
END
$$;

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint WHERE conname = 'uq_processed_template_metric_natural'
    ) THEN
        ALTER TABLE processed_template_metric
            ADD CONSTRAINT uq_processed_template_metric_natural
            UNIQUE (patient_id, study_id, measured_at);
    END IF;
END
$$;

SELECT create_hypertable('processed_template_metric', 'measured_at', if_not_exists => TRUE);

CREATE INDEX IF NOT EXISTS idx_processed_template_metric_patient_study
    ON processed_template_metric (patient_id, study_id, measured_at DESC);
