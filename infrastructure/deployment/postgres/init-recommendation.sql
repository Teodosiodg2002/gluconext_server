CREATE TABLE IF NOT EXISTS recommendations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    study_id UUID NOT NULL,
    patient_id UUID NOT NULL,
    analytic_id UUID,
    predicted_value DOUBLE PRECISION,
    recommendation_text TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_recommendations_study_patient
    ON recommendations (study_id, patient_id);

CREATE INDEX IF NOT EXISTS idx_recommendations_created_at
    ON recommendations (created_at DESC);
