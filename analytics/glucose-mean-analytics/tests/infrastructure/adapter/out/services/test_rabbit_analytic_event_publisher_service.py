from datetime import datetime
from unittest.mock import Mock
from uuid import UUID

import pika
import pytest

from domain.exceptions.messaging_unavailable import MessagingUnavailable
from domain.model.analytic_record import AnalyticRecord
from infrastructure.adapter.out.services.rabbit_analytic_event_publisher_service import (
    RabbitAnalyticEventPublisherService,
)


@pytest.fixture
def rabbit_config():
    config = Mock()
    config.exchange_name = "gluconext.events"
    config.routing_key_outgoing = "com.gluconext.analytics.mean"
    return config


@pytest.fixture
def analytic_record():
    return AnalyticRecord(
        study_id="study-1",
        patient_id="patient-1",
        predicted_value=135.0,
        predicted_at=datetime(2025, 3, 14, 10, 30, 0),
        id=UUID("550e8400-e29b-41d4-a716-446655440003"),
    )


def test_publish_publishes_json_to_configured_exchange(rabbit_config, analytic_record):
    # Arrange
    mock_channel = Mock()
    mock_provider = Mock()
    mock_provider.get_channel.return_value = mock_channel
    publisher = RabbitAnalyticEventPublisherService(mock_provider, rabbit_config)

    # Act
    publisher.publish(analytic_record)

    # Assert
    mock_channel.basic_publish.assert_called_once()
    call = mock_channel.basic_publish.call_args
    assert call.kwargs["exchange"] == "gluconext.events"
    assert call.kwargs["routing_key"] == "com.gluconext.analytics.mean"
    assert '"predicted_value": 135.0' in call.kwargs["body"]


def test_publish_raises_messaging_unavailable_on_amqp_connection_error(
    rabbit_config, analytic_record
):
    # Arrange
    mock_channel = Mock()
    mock_channel.basic_publish.side_effect = pika.exceptions.AMQPConnectionError(
        "connection refused"
    )
    mock_provider = Mock()
    mock_provider.get_channel.return_value = mock_channel
    publisher = RabbitAnalyticEventPublisherService(mock_provider, rabbit_config)

    # Act & Assert
    with pytest.raises(MessagingUnavailable) as exc_info:
        publisher.publish(analytic_record)

    assert "Error AMQP al publicar evento de analytics de media" in str(exc_info.value)
    assert isinstance(exc_info.value.__cause__, pika.exceptions.AMQPConnectionError)


def test_publish_raises_messaging_unavailable_when_get_channel_fails(
    rabbit_config, analytic_record
):
    # Arrange
    mock_provider = Mock()
    mock_provider.get_channel.side_effect = pika.exceptions.AMQPConnectionError(
        "broker down"
    )
    publisher = RabbitAnalyticEventPublisherService(mock_provider, rabbit_config)

    # Act & Assert
    with pytest.raises(MessagingUnavailable):
        publisher.publish(analytic_record)
