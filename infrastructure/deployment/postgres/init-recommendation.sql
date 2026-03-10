CREATE TABLE IF NOT EXISTS recommendations (
    id SERIAL PRIMARY KEY,
    study_id VARCHAR(255) NOT NULL,
    patient_id VARCHAR(255) NOT NULL,
    analytic_id INTEGER,
    predicted_value DOUBLE PRECISION NOT NULL,
    recommendation_text VARCHAR(1024) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_recommendations_study_patient ON recommendations (study_id, patient_id);
CREATE INDEX IF NOT EXISTS idx_recommendations_created_at ON recommendations (created_at DESC);
