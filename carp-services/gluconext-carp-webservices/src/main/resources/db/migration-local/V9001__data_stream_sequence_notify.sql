-- Local migration: trigger NOTIFY for mirroring scheduler.
-- Keeps custom infrastructure logic outside upstream migrations.

CREATE OR REPLACE FUNCTION notify_data_stream_changes()
RETURNS TRIGGER AS $$
BEGIN
    PERFORM pg_notify(
        'data_stream_sequence_changes',
        json_build_object(
            'operation', TG_OP,
            'record_id', NEW.id,
            'timestamp', now()
        )::text
    );
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS data_stream_insert_notify ON data_stream_sequence;
CREATE TRIGGER data_stream_insert_notify
AFTER INSERT ON data_stream_sequence
FOR EACH ROW
EXECUTE FUNCTION notify_data_stream_changes();

DROP TRIGGER IF EXISTS data_stream_update_notify ON data_stream_sequence;
CREATE TRIGGER data_stream_update_notify
AFTER UPDATE ON data_stream_sequence
FOR EACH ROW
EXECUTE FUNCTION notify_data_stream_changes();

CREATE INDEX IF NOT EXISTS idx_data_stream_sequence_id
ON data_stream_sequence(id);

CREATE INDEX IF NOT EXISTS idx_data_stream_sequence_created_by
ON data_stream_sequence(created_by);

CREATE INDEX IF NOT EXISTS idx_data_stream_sequence_created_at
ON data_stream_sequence(created_at);
