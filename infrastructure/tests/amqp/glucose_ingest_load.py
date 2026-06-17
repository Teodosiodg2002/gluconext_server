#!/usr/bin/env python3
"""Generador de carga AMQP para glucose-processor."""
from __future__ import annotations

import argparse
import json
import os
import time
import uuid

import pika

from load_test_ids import DEFAULT_LOAD_STUDY_ID, load_patient_id


def main() -> None:
    parser = argparse.ArgumentParser(description="Carga sostenida de mensajes de glucosa")
    parser.add_argument("--host", default="localhost")
    parser.add_argument("--port", type=int, default=5672)
    parser.add_argument("--user", default="admin")
    parser.add_argument("--password", default="admin")
    parser.add_argument("--rate", type=int, default=50, help="mensajes por segundo")
    parser.add_argument("--duration", type=int, default=60, help="duración en segundos")
    parser.add_argument("--patients", type=int, default=50, help="pacientes distintos (round-robin)")
    parser.add_argument("--study-id", default=os.environ.get("LOAD_STUDY_ID", DEFAULT_LOAD_STUDY_ID))
    args = parser.parse_args()

    credentials = pika.PlainCredentials(args.user, args.password)
    connection = pika.BlockingConnection(
        pika.ConnectionParameters(host=args.host, port=args.port, credentials=credentials)
    )
    channel = connection.channel()

    interval = 1.0 / args.rate
    end = time.time() + args.duration
    sent = 0

    while time.time() < end:
        now_us = int(time.time() * 1_000_000)
        body = {
            "event_type": "MEASUREMENT_RECORDED",
            "data_type": "glucose",
            "patient_id": load_patient_id(sent % args.patients),
            "study_id": args.study_id,
            "measured_at": now_us,
            "source_id": sent,
            "event_id": str(uuid.uuid4()),
            "payload": {"value": 110 + (sent % 40), "unit": "mg/dL"},
        }
        channel.basic_publish(
            exchange="gluconext.events",
            routing_key="com.gluconext.glucose",
            body=json.dumps(body).encode(),
            properties=pika.BasicProperties(delivery_mode=2),
        )
        sent += 1
        time.sleep(interval)

    connection.close()
    print(f"Enviados {sent} mensajes ({sent / args.duration:.1f} msg/s)")


if __name__ == "__main__":
    main()
