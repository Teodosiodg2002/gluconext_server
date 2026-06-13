from datetime import datetime
from unittest.mock import Mock

import pika
import pytest

from domain.exceptions.messaging_unavailable import MessagingUnavailable
from domain.model.step_record import StepRecord
from infrastructure.adapter.out.service.rabbit_processed_step_event_publisher_service import (
    RabbitProcessedStepEventPublisherService,
)


@pytest.fixture
def rabbit_config():
    config = Mock()
    config.exchange_name = "gluconext.events"
    config.routing_key_outgoing = "com.gluconext.step.processed"
    return config


@pytest.fixture
def step_record():
    return StepRecord(
        patient_id="patient-1",
        study_id="study-1",
        step_count=5000,
        unit="count",
        measured_at=datetime(2025, 3, 14, 10, 0, 0),
    )


def test_publish_publishes_json_to_configured_exchange(rabbit_config, step_record):
    # Arrange
    mock_channel = Mock()
    mock_provider = Mock()
    mock_provider.get_channel.return_value = mock_channel
    publisher = RabbitProcessedStepEventPublisherService(mock_provider, rabbit_config)

    # Act
    publisher.publish(step_record)

    # Assert
    mock_channel.basic_publish.assert_called_once()
    call = mock_channel.basic_publish.call_args
    assert call.kwargs["exchange"] == "gluconext.events"
    assert call.kwargs["routing_key"] == "com.gluconext.step.processed"


def test_publish_raises_messaging_unavailable_on_amqp_connection_error(
    rabbit_config, step_record
):
    # Arrange
    mock_channel = Mock()
    mock_channel.basic_publish.side_effect = pika.exceptions.AMQPConnectionError(
        "connection refused"
    )
    mock_provider = Mock()
    mock_provider.get_channel.return_value = mock_channel
    publisher = RabbitProcessedStepEventPublisherService(mock_provider, rabbit_config)

    # Act & Assert
    with pytest.raises(MessagingUnavailable) as exc_info:
        publisher.publish(step_record)

    assert "Error AMQP when publishing processed step event" in str(exc_info.value)
    assert isinstance(exc_info.value.__cause__, pika.exceptions.AMQPConnectionError)


def test_publish_raises_messaging_unavailable_when_get_channel_fails(
    rabbit_config, step_record
):
    # Arrange
    mock_provider = Mock()
    mock_provider.get_channel.side_effect = pika.exceptions.AMQPConnectionError(
        "broker down"
    )
    publisher = RabbitProcessedStepEventPublisherService(mock_provider, rabbit_config)

    # Act & Assert
    with pytest.raises(MessagingUnavailable):
        publisher.publish(step_record)
