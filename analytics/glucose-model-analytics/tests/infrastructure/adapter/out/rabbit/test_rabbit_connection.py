# TFM (US #7, tarea #11): tests de por dónde llegan los avisos.
from unittest.mock import patch

import pytest

from domain.exceptions import MessagingUnavailable
from infrastructure.adapter.out.config.rabbitmq_config import RabbitMQConfig
from infrastructure.adapter.out.rabbit import rabbit_connection

CONFIG = RabbitMQConfig(rabbit_host="x", rabbit_port=5672, rabbit_user="x", rabbit_password="x")


def test_it_has_its_own_queue_with_the_messages_the_other_analytics_receive():
    """Si compartiera cola con otra, cada aviso le llegaría solo a una de las dos."""
    with patch.object(rabbit_connection.pika, "BlockingConnection") as connection:
        _, channel = rabbit_connection.connect_analytics_consumer(CONFIG)
    assert channel is connection.return_value.channel.return_value
    channel.queue_declare.assert_called_once_with(queue="analytics_glucose_model_queue", durable=True)
    channel.queue_bind.assert_called_once_with(
        exchange="gluconext.events",
        queue="analytics_glucose_model_queue",
        routing_key="com.gluconext.glucose_rounded.processed",
    )


def test_rabbitmq_that_does_not_answer():
    with patch.object(rabbit_connection.pika, "BlockingConnection", side_effect=OSError):
        with pytest.raises(MessagingUnavailable):
            rabbit_connection.connect_analytics_consumer(CONFIG)
