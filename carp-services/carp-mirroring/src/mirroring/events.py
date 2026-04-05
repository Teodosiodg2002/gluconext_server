import json
import logging
import hashlib
from datetime import datetime

import pika

from config.rabbitmq_settings import RabbitMQSettings

logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)

def generate_event_id(row_id: int, measurement_index: int) -> str:
    return hashlib.sha256(f"{row_id}-{measurement_index}".encode()).hexdigest()

def extract_glucose_events(rows) -> list[tuple[dict, int]]:
    events = []
    for row in rows:
        try:
            row_id = row["sequence_id"]
            snapshot = row["snapshot"]
            user_id = row["user_id"]
            study_id = row["study_id"]

            if not isinstance(snapshot, dict):
                continue

            for measurement_index, item in enumerate(snapshot.get("measurements", [])):
                data = item.get("data", {})
                data_type = data.get("__type", "")

                event_id = generate_event_id(row_id, measurement_index)
                
                if "glucoseconcentration" in data_type.lower():
                    glucose_value = data.get("concentrationMgDl")
                    sensor_time = item.get("sensorStartTime")
                    if glucose_value is not None:
                        events.append(
                            (
                                {
                                    "event_type": "GLUCOSE_MEASURED",
                                    "patient_id": user_id,
                                    "glucose_mg_dl": glucose_value,
                                    "study_id": study_id,
                                    "timestamp": sensor_time,
                                    "source_id": row_id,
                                    "event_id": event_id,
                                    "received_at": datetime.now().isoformat(),
                                },
                                row_id,
                            )
                        )
                        logger.debug(
                            "glucose measurement mg_dl=%s study_id=%s patient_id=%s",
                            glucose_value,
                            study_id,
                            user_id,
                        )
                if "stepcount" in data_type.lower():
                    step_count = data.get("steps")
                    sensor_time = item.get("sensorStartTime")
                    if step_count is not None:
                        events.append(
                            (
                                {
                                    "event_type": "STEP_COUNT_MEASURED",
                                    "patient_id": user_id,
                                    "step_count": step_count,
                                    "study_id": study_id,
                                    "timestamp": sensor_time,
                                    "source_id": row_id,
                                    "event_id": event_id,
                                    "received_at": datetime.now().isoformat(),
                                },
                                row_id,
                            )
                        )
                        logger.debug(
                            "step count measurement patient_id=%s step_count=%s study_id=%s",
                            user_id,
                            step_count,
                            study_id,
                        )
        except Exception as e:
            logger.error("snapshot sequence id=%s: %s", row.get("sequence_id", "?"), e)
    return events


def routing_key_for_event(event_payload: dict, settings: RabbitMQSettings) -> str:
    et = event_payload.get("event_type")
    if et == "GLUCOSE_MEASURED":
        return settings.routing_key_glucose
    if et == "STEP_COUNT_MEASURED":
        return settings.routing_key_step
    logger.warning("unknown event type %s, using glucose routing", et)
    return settings.routing_key_glucose


def publish_events(events, rabbit_channel, settings: RabbitMQSettings) -> None:
    for event_payload, _ in events:
        rabbit_channel.basic_publish(
            exchange=settings.exchange_name,
            routing_key=routing_key_for_event(event_payload, settings),
            body=json.dumps(event_payload),
            properties=pika.BasicProperties(delivery_mode=2),
        )
