#!/usr/bin/env python3
"""Semilla datos de glucosa para pruebas de carga (publica N mensajes AMQP)."""
from __future__ import annotations

import argparse
import json
import os
import time
import uuid

import pika

from load_test_ids import DEFAULT_LOAD_PATIENT_ID, DEFAULT_LOAD_STUDY_ID


def publish_messages(
    *,
    host: str,
    port: int,
    user: str,
    password: str,
    count: int,
    patient_id: str,
    study_id: str,
    base_value: float,
) -> int:
    credentials = pika.PlainCredentials(user, password)
    connection = pika.BlockingConnection(
        pika.ConnectionParameters(host=host, port=port, credentials=credentials)
    )
    channel = connection.channel()
    now_us = int(time.time() * 1_000_000)

    for i in range(count):
        body = {
            "event_type": "MEASUREMENT_RECORDED",
            "data_type": "glucose",
            "patient_id": patient_id,
            "study_id": study_id,
            "measured_at": now_us - (count - 1 - i) * 60 * 1_000_000,
            "source_id": i + 1,
            "event_id": str(uuid.uuid4()),
            "payload": {"value": base_value + (i % 10), "unit": "mg/dL"},
        }
        channel.basic_publish(
            exchange="gluconext.events",
            routing_key="com.gluconext.glucose",
            body=json.dumps(body).encode(),
            properties=pika.BasicProperties(delivery_mode=2),
        )

    connection.close()
    return count


def main() -> None:
    parser = argparse.ArgumentParser(description="Semilla mensajes de glucosa en RabbitMQ")
    parser.add_argument("--host", default="localhost")
    parser.add_argument("--port", type=int, default=5672)
    parser.add_argument("--user", default="admin")
    parser.add_argument("--password", default="admin")
    parser.add_argument("--count", type=int, default=20)
    parser.add_argument(
        "--patient-id",
        default=os.environ.get("LOAD_PATIENT_ID", DEFAULT_LOAD_PATIENT_ID),
    )
    parser.add_argument(
        "--study-id",
        default=os.environ.get("LOAD_STUDY_ID", DEFAULT_LOAD_STUDY_ID),
    )
    parser.add_argument("--base-value", type=float, default=120.0)
    args = parser.parse_args()

    sent = publish_messages(
        host=args.host,
        port=args.port,
        user=args.user,
        password=args.password,
        count=args.count,
        patient_id=args.patient_id,
        study_id=args.study_id,
        base_value=args.base_value,
    )
    print(f"Publicados {sent} mensajes → patient={args.patient_id}, study={args.study_id}")


if __name__ == "__main__":
    main()
