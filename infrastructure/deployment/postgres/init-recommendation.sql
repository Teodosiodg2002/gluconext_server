CREATE TABLE IF NOT EXISTS recommendations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    study_id VARCHAR(255) NOT NULL,
    patient_id VARCHAR(255) NOT NULL,
    analytic_id UUID,
    predicted_value DOUBLE PRECISION NOT NULL,
    recommendation_text VARCHAR(1024) NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT (NOW() AT TIME ZONE 'UTC')
);

CREATE INDEX IF NOT EXISTS idx_recommendations_study_patient
    ON recommendations (study_id, patient_id);

CREATE INDEX IF NOT EXISTS idx_recommendations_created_at
    ON recommendations (created_at DESC);
