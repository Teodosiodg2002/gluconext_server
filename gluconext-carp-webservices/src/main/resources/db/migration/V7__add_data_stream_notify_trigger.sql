-- Migration: Agregar trigger NOTIFY para mirroring eficiente
-- Propósito: Notificar cambios en data_stream_sequence en lugar de hacer polling
-- Creado: 2026-02-01

-- Crear función que dispara notificaciones
CREATE OR REPLACE FUNCTION notify_data_stream_changes()
RETURNS TRIGGER AS $$
BEGIN
    -- Notificar a los listeners que hay cambios en la tabla
    -- El mirroring puede usar LISTEN data_stream_sequence_changes para recibir estas notificaciones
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

-- Crear el trigger en INSERT
DROP TRIGGER IF EXISTS data_stream_insert_notify ON data_stream_sequence;
CREATE TRIGGER data_stream_insert_notify
AFTER INSERT ON data_stream_sequence
FOR EACH ROW
EXECUTE FUNCTION notify_data_stream_changes();

-- Crear índice en ID para optimizar queries incrementales
CREATE INDEX IF NOT EXISTS idx_data_stream_sequence_id
ON data_stream_sequence(id);

-- Crear índice en created_by para filtros por paciente
CREATE INDEX IF NOT EXISTS idx_data_stream_sequence_created_by
ON data_stream_sequence(created_by);

-- Crear índice en created_at para análisis temporal
CREATE INDEX IF NOT EXISTS idx_data_stream_sequence_created_at
ON data_stream_sequence(created_at);
