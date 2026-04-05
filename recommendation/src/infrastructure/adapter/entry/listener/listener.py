import json
import logging
import time
from contextlib import contextmanager
from uuid import UUID

import pika

from application.service.recommendation_service import RecommendationService
from infrastructure.adapter.config.rabbitmq_settings import RabbitMQSettings

logger = logging.getLogger(__name__)

_RECONNECT_LOG_INTERVAL_SEC = 20.0


@contextmanager
def _suppress_pika_logging():
    root = logging.getLogger("pika")
    prev = root.level
    root.setLevel(logging.CRITICAL)
    try:
        yield
    finally:
        root.setLevel(prev)


def run_processor(recommendation_service: RecommendationService):
    settings = RabbitMQSettings()

    def callback(ch, method, properties, body):
        try:
            message = json.loads(body)
            logger.info("Analytics message received for recommendation: %s", message)

            study_id = message.get("study_id")
            patient_id = message.get("patient_id")
            predicted_value = float(message.get("predicted_value"))
            _raw_analytic_id = message.get("id")
            analytic_id = UUID(_raw_analytic_id) if _raw_analytic_id else None

            if not study_id or not patient_id:
                logger.warning(
                    "Missing study_id or patient_id in message, skipping."
                )
                ch.basic_ack(delivery_tag=method.delivery_tag)
                return

            saved = recommendation_service.process_analytic(
                study_id=study_id,
                patient_id=patient_id,
                predicted_value=predicted_value,
                analytic_id=analytic_id,
            )
            if saved:
                logger.info(
                    "Recommendation saved: study_id=%s, patient_id=%s, value=%s",
                    study_id,
                    patient_id,
                    predicted_value,
                )

            ch.basic_ack(delivery_tag=method.delivery_tag)
        except Exception as e:
            logger.error("Error processing analytics message for recommendation: %s", e)
            ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)

    credentials = pika.PlainCredentials(settings.rabbit_user, settings.rabbit_password)
    next_reconnect_log_at = 0.0

    while True:
        try:
            with _suppress_pika_logging():
                connection = pika.BlockingConnection(
                    pika.ConnectionParameters(
                        host=settings.rabbit_host,
                        credentials=credentials,
                        heartbeat=600,
                        connection_attempts=1,
                        retry_delay=1,
                        socket_timeout=10,
                    )
                )
                channel = connection.channel()
                channel.exchange_declare(
                    exchange=settings.exchange_name,
                    exchange_type="topic",
                    durable=True,
                )
                channel.queue_declare(queue=settings.queue_name, durable=True)
                channel.queue_bind(
                    queue=settings.queue_name,
                    exchange=settings.exchange_name,
                    routing_key=settings.routing_key_incoming,
                )

            logger.info(
                "RabbitMQ connected (host=%s, exchange=%s, queue=%s)",
                settings.rabbit_host,
                settings.exchange_name,
                settings.queue_name,
            )

            channel.basic_qos(prefetch_count=1)
            channel.basic_consume(queue=settings.queue_name, on_message_callback=callback)
            channel.start_consuming()

        except Exception as e:
            now = time.monotonic()
            if now >= next_reconnect_log_at:
                logger.warning(
                    "RabbitMQ unavailable (%s). Retrying in 5s…",
                    e,
                )
                next_reconnect_log_at = now + _RECONNECT_LOG_INTERVAL_SEC
            time.sleep(5)
