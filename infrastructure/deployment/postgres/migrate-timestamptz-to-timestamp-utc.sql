-- Migra columnas de instantes a TIMESTAMP sin zona, guardando la hora en UTC


ALTER TABLE processed_glucose
    ALTER COLUMN measured_at TYPE timestamp without time zone
        USING measured_at AT TIME ZONE 'UTC',
    ALTER COLUMN processed_at TYPE timestamp without time zone
        USING processed_at AT TIME ZONE 'UTC';

ALTER TABLE processed_step
    ALTER COLUMN measured_at TYPE timestamp without time zone
        USING measured_at AT TIME ZONE 'UTC',
    ALTER COLUMN processed_at TYPE timestamp without time zone
        USING processed_at AT TIME ZONE 'UTC';

ALTER TABLE processed_glucose_rounded
    ALTER COLUMN measured_at TYPE timestamp without time zone
        USING measured_at AT TIME ZONE 'UTC',
    ALTER COLUMN measured_at_rounded TYPE timestamp without time zone
        USING measured_at_rounded AT TIME ZONE 'UTC',
    ALTER COLUMN processed_at TYPE timestamp without time zone
        USING processed_at AT TIME ZONE 'UTC';

ALTER TABLE analytics
    ALTER COLUMN processed_at TYPE timestamp without time zone
        USING processed_at AT TIME ZONE 'UTC',
    ALTER COLUMN predicted_at TYPE timestamp without time zone
        USING predicted_at AT TIME ZONE 'UTC';

ALTER TABLE recommendations
    ALTER COLUMN created_at TYPE timestamp without time zone
        USING created_at AT TIME ZONE 'UTC',
    ALTER COLUMN created_at SET DEFAULT (NOW() AT TIME ZONE 'UTC');
