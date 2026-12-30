# TFM (US #7, tarea #11): tests de qué se hace con cada aviso: darlo por hecho, repetirlo o descartarlo.
import json
import logging
from unittest.mock import Mock

import pytest

from domain.exceptions import AnalyticsStoreUnavailable
from infrastructure.scheduler.batch_consumer_config import BatchConsumerConfig
from infrastructure.scheduler.processed_glucose_consumer_handler import ProcessedGlucoseConsumerHandler

BODY = json.dumps({"patient_id": "marta", "study_id": "estudio"}).encode()


def deliver(use_case, *bodies):
    channel = Mock()
    config = BatchConsumerConfig(batch_size=len(bodies), flush_interval_seconds=60)
    handler = ProcessedGlucoseConsumerHandler(use_case, config)
    for tag, body in enumerate(bodies, start=1):
        handler.handle_message(channel, Mock(delivery_tag=tag), None, body)
    return channel


def test_messages_are_predicted_together_and_marked_as_done(caplog):
    caplog.set_level(logging.DEBUG)
    use_case = Mock()
    channel = deliver(use_case, BODY, BODY)
    [messages] = use_case.execute_batch.call_args.args
    assert [message.patient_id for message in messages] == ["marta", "marta"]
    channel.basic_ack.assert_called_once_with(delivery_tag=2, multiple=True)
    channel.basic_nack.assert_not_called()
    assert "marta" not in caplog.text


@pytest.mark.parametrize(("error", "again"), [(AnalyticsStoreUnavailable("no contesta"), True), (RuntimeError("otro"), False)])
def test_only_a_database_error_is_tried_again(error, again):
    channel = deliver(Mock(execute_batch=Mock(side_effect=error)), BODY, BODY)
    assert [call.kwargs for call in channel.basic_nack.call_args_list] == [
        {"delivery_tag": 1, "requeue": again},
        {"delivery_tag": 2, "requeue": again},
    ]
    channel.basic_ack.assert_not_called()


def test_message_that_cannot_be_read_is_discarded():
    use_case = Mock()
    channel = deliver(use_case, b"esto no es un aviso")
    channel.basic_nack.assert_called_once_with(delivery_tag=1, requeue=False)
    use_case.execute_batch.assert_not_called()


def test_empty_batch_does_nothing():
    use_case = Mock()
    ProcessedGlucoseConsumerHandler(use_case, BatchConsumerConfig())._flush_batch(Mock(), [])
    use_case.execute_batch.assert_not_called()
