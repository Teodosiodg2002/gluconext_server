import datetime
import json
import logging
import time
from contextlib import contextmanager

import pika

from application.service.analytics_service import AnalyticsService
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


def process_message(body: bytes, analytics_service: AnalyticsService):
    message = json.loads(body)
    now_utc = datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None)
    two_hours_ago = now_utc - datetime.timedelta(hours=2)
    return analytics_service.predict_value(
        message["study_id"],
        message["patient_id"],
        two_hours_ago,
        now_utc,
    )


def run_processor(analytics_service: AnalyticsService):
    settings = RabbitMQSettings()

    def callback(ch, method, properties, body):
        try:
            logger.info("Processed glucose event received: %s", body.decode())
            record = process_message(body, analytics_service)
            logger.info("Predicted value: %s", record)
            ch.basic_ack(delivery_tag=method.delivery_tag)
        except Exception as e:
            logger.error("Error processing processed glucose event: %s", e)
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
