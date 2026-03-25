import json
import logging
import time

import pika

from application.service.recommendation_service import RecommendationService
from infrastructure.adapter.config.rabbitmq_settings import RabbitMQSettings

settings = RabbitMQSettings()
logger = logging.getLogger(__name__)


def run_processor(recommendation_service: RecommendationService):
    def callback(ch, method, properties, body):
        try:
            message = json.loads(body)
            logger.info(f"📥 Analytic recibido para recomendación: {message}")

            study_id = message.get("study_id")
            patient_id = message.get("patient_id")
            predicted_value = float(message.get("predicted_value"))
            analytic_id = message.get("id")
            predicted_at = message.get("predicted_at")  # opcional, no lo usamos para la lógica

            if not study_id or not patient_id:
                logger.warning("Faltan study_id o patient_id en el mensaje, se omite.")
                ch.basic_ack(delivery_tag=method.delivery_tag)
                return

            saved = recommendation_service.process_analytic(
                study_id=study_id,
                patient_id=patient_id,
                predicted_value=predicted_value,
                analytic_id=analytic_id,
            )
            if saved:
                logger.info(f"✅ Recomendación guardada: study_id={study_id}, patient_id={patient_id}, value={predicted_value}")

            ch.basic_ack(delivery_tag=method.delivery_tag)
        except Exception as e:
            logger.error(f"❌ Error al procesar analytic para recomendación: {e}")
            ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)

    credentials = pika.PlainCredentials(settings.rabbit_user, settings.rabbit_password)

    while True:
        try:
            connection = pika.BlockingConnection(
                pika.ConnectionParameters(
                    host=settings.rabbit_host,
                    credentials=credentials,
                    heartbeat=600,
                )
            )
            channel = connection.channel()

            logger.info(f"🔍 Conectado a RabbitMQ en {settings.rabbit_host}")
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

            logger.info("🎧 Esperando analytics para generar recomendaciones... (Ctrl+C para salir)")

            channel.basic_qos(prefetch_count=1)
            channel.basic_consume(queue=settings.queue_name, on_message_callback=callback)
            channel.start_consuming()
        except Exception as e:
            logger.error(f"⚠️ Error de conexión RabbitMQ: {e}. Reintentando en 5s...")
            time.sleep(5)
