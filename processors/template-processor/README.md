Plantilla de processor (copiar carpeta completa y personalizar)

1) Copia `processor-template` a `nombre-processor` (ej. `spo2-processor`).

2) Sustitución global sugerida (ajusta a tu caso). Orden recomendado:
   - `TemplateMetric`     -> TuNombre en PascalCase (ej. SpO2, HeartRate)
   - `template_metric`    -> tu_nombre en snake_case (ej. spo2, heart_rate)
   - `measure_value`      -> el campo numérico del JSON y del modelo (ej. saturation_pct)
   - `measureValue`       -> misma idea en camelCase si lo usas en APIs externas
   - `processed_template_metric` -> tabla SQL (ej. processed_spo2)
   - `carp_template_metric`      -> routing key que publicará el mirroring
   - `template_metric_processing_queue` -> nombre de cola RabbitMQ

3) Revisa tras el reemplazo:
   - src/infrastructure/adapter/config/rabbitmq_config.py (cola, routing, exchange por defecto)
   - src/main.py (puerto HTTP; cambia 6090 si choca)
   - Payload JSON del mirroring: claves deben coincidir con el DTO (patient_id, study_id,
     timestamp en ms, y tu campo en lugar de measure_value).
   - Tipo del medido: float en plantilla; cámbialo a int en Record/Entity/DTO/Response si aplica.

4) Base de datos Timescale: usa `infrastructure/deployment/postgres/init-template-metric.sql`
   como referencia (o cópialo renombrando tabla/columnas). Incluye PK compuesta,
   hypertable y `UNIQUE (patient_id, study_id, measured_at)`; el repositorio hace
   `ON CONFLICT DO NOTHING` sobre `uq_processed_template_metric_natural`.

5) Variables de entorno (mismas ideas que el resto de processors):
   DB_*, RABBIT_*, y las que exponga BaseSettings en database_config / rabbitmq_config.
