# TFM (US #7, tarea #11): tests de lo que se manda a Recommendation.
import json
import logging
from datetime import datetime
from unittest.mock import Mock
from uuid import UUID

import pika
import pytest

from domain.exceptions import MessagingUnavailable
from domain.model.analytic_record import AnalyticRecord
from infrastructure.adapter.out.services.rabbit_analytic_event_publisher_service import (
    RabbitAnalyticEventPublisherService,
)

RECORD = AnalyticRecord(
    "estudio", "marta", 188.6, "modelo-2", datetime(2026, 12, 30, 13), UUID("550e8400-e29b-41d4-a716-446655440000")
)


@pytest.fixture
def channel():
    return Mock()


@pytest.fixture
def publisher(channel):
    config = Mock(exchange_name="gluconext.events", routing_key_outgoing="com.gluconext.prediction_analytics")
    return RabbitAnalyticEventPublisherService(Mock(get_channel=Mock(return_value=channel)), config)


def test_message_is_the_one_recommendation_expects_and_does_not_name_the_model(publisher, channel, caplog):
    caplog.set_level(logging.DEBUG)
    publisher.publish(RECORD)
    sent = channel.basic_publish.call_args.kwargs
    assert (sent["exchange"], sent["routing_key"]) == ("gluconext.events", "com.gluconext.prediction_analytics")
    # Los mismos campos que manda glucose-weight-linear-analytics.
    assert json.loads(sent["body"]) == {
        "analytic_id": "550e8400-e29b-41d4-a716-446655440000", "study_id": "estudio", "patient_id": "marta",
        "predicted_value": 188.6, "predicted_at": "2026-12-30T13:00:00",
    }
    assert "marta" not in caplog.text


def test_rabbitmq_that_does_not_answer(publisher, channel):
    channel.basic_publish.side_effect = pika.exceptions.AMQPConnectionError()
    with pytest.raises(MessagingUnavailable):
        publisher.publish(RECORD)
