-- Base de estado del servicio carp-mirroring (progreso + copia de lecturas). No forma parte de CARP.

CREATE TABLE mirroring_checkpoint (
    source TEXT PRIMARY KEY,
    last_sequence_id BIGINT NOT NULL,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE mirroring_read (
    sequence_id BIGINT PRIMARY KEY,
    user_id TEXT,
    study_id TEXT,
    snapshot JSONB NOT NULL,
    read_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX mirroring_read_read_at_idx ON mirroring_read (read_at);
