-- Base de datos de mirroring.
CREATE TABLE mirroring_data_sequence (
    sequence_id BIGINT PRIMARY KEY,
    patient_id TEXT,
    study_id TEXT,
    snapshot JSONB NOT NULL,
    received_by_carp_at TIMESTAMPTZ NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX mirroring_data_sequence_created_at_idx ON mirroring_data_sequence (created_at);
