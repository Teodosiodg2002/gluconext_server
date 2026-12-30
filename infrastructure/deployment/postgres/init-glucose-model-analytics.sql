-- TFM (US #7, tarea #11): como la tabla de glucose-weight-linear-analytics, con el nombre del modelo que hizo cada
-- predicción. De ese nombre se puede deducir el sexo del paciente: esta base de datos no publica ningún puerto.
CREATE EXTENSION IF NOT EXISTS timescaledb;

CREATE TABLE IF NOT EXISTS glucose_model_analytics (
    id UUID NOT NULL DEFAULT gen_random_uuid(),
    patient_id UUID NOT NULL,
    study_id UUID NOT NULL,
    predicted_value DOUBLE PRECISION NOT NULL,
    model_name TEXT NOT NULL,
    predicted_at TIMESTAMPTZ NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    CONSTRAINT pk_glucose_model_analytics PRIMARY KEY (id, predicted_at),
    CONSTRAINT uq_glucose_model_analytics UNIQUE (patient_id, study_id, predicted_at)
);

SELECT create_hypertable('glucose_model_analytics', 'predicted_at', if_not_exists => TRUE);

-- Se busca por la hora en que se calculó, no por la que predice: así sale en la web al momento.
CREATE INDEX IF NOT EXISTS idx_glucose_model_analytics
    ON glucose_model_analytics (patient_id, study_id, created_at DESC);
