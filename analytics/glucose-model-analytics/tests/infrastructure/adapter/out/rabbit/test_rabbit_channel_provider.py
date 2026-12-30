# TFM (US #7, tarea #11): copia de glucose-weight-linear-analytics, sin cambios.
from unittest.mock import Mock, patch

import pika
import pytest

from domain.exceptions.messaging_unavailable import MessagingUnavailable
from infrastructure.adapter.out.rabbit.rabbit_channel_provider import RabbitChannelProvider


@pytest.fixture
def rabbit_config():
    return Mock()


def test_get_channel_returns_cached_open_channel(rabbit_config):
    # Arrange
    provider = RabbitChannelProvider(rabbit_config)
    mock_channel = Mock()
    mock_channel.is_open = True
    mock_connection = Mock()
    mock_connection.is_open = True
    provider._connection = mock_connection
    provider._channel = mock_channel

    # Act
    channel = provider.get_channel()

    # Assert
    assert channel is mock_channel


@patch("infrastructure.adapter.out.rabbit.rabbit_channel_provider.rabbit_connect")
def test_get_channel_reconnects_when_connection_closed(mock_connect, rabbit_config):
    # Arrange
    mock_channel = Mock()
    mock_channel.is_open = True
    mock_connection = Mock()
    mock_connection.is_open = True
    mock_connect.return_value = (mock_connection, mock_channel)
    provider = RabbitChannelProvider(rabbit_config)

    # Act
    channel = provider.get_channel()

    # Assert
    mock_connect.assert_called_once_with(rabbit_config)
    assert channel is mock_channel


@patch("infrastructure.adapter.out.rabbit.rabbit_channel_provider.rabbit_connect")
def test_get_channel_raises_messaging_unavailable_when_channel_missing(
    mock_connect, rabbit_config
):
    # Arrange
    mock_connection = Mock()
    mock_connection.is_open = True
    mock_connect.return_value = (mock_connection, None)
    provider = RabbitChannelProvider(rabbit_config)

    # Act & Assert
    with pytest.raises(MessagingUnavailable, match="no channel available"):
        provider.get_channel()


@patch("infrastructure.adapter.out.rabbit.rabbit_channel_provider.rabbit_connect")
def test_get_channel_propagates_amqp_connection_error(mock_connect, rabbit_config):
    # Arrange
    mock_connect.side_effect = pika.exceptions.AMQPConnectionError("unreachable")
    provider = RabbitChannelProvider(rabbit_config)

    # Act & Assert
    with pytest.raises(pika.exceptions.AMQPConnectionError):
        provider.get_channel()
