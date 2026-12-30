# TFM (US #7, tarea #11): tests de predecir con el modelo de cada paciente. Pacientes y lecturas son inventados.
import logging
from datetime import datetime, timedelta, timezone
from unittest.mock import Mock

import pytest

from application.dto.processed_glucose_message_dto import ProcessedGlucoseMessageDto
from application.service.analytics_service import AnalyticsService, latest_readings
from domain.exceptions import AnalyticsStoreUnavailable, ModelSelectorUnavailable
from domain.model.glucose_record import GlucoseRecord
from infrastructure.adapter.out.dto.data_search_response import DataSearchResponse

RISING = [110, 115, 121, 128, 136, 143, 149, 154]
NOON = datetime(2026, 12, 30, 12, 0, tzinfo=timezone.utc)


def every_quarter(values):
    return [GlucoseRecord(glucose_value=v, measured_at_rounded=NOON + timedelta(minutes=15 * i)) for i, v in enumerate(values)]


def fake_model(answer, window_length=8, minutes_ahead=60):
    return Mock(window_length=window_length, minutes_ahead=minutes_ahead, predict=Mock(side_effect=[answer] * 9))


def message(patient, study="estudio"):
    return ProcessedGlucoseMessageDto(patient_id=patient, study_id=study)


class Setup:
    """El servicio con todo lo de fuera imitado. «models» dice qué contesta el selector por cada paciente."""

    def __init__(self, models, readings=None):
        readings = readings or {}
        self.models = models
        self.selector = Mock()
        self.selector.find_model.side_effect = self._find
        self.source = Mock()
        self.source.search_data_batch.side_effect = lambda queries: [
            DataSearchResponse(data=every_quarter(readings.get(query.patient_id, RISING))) for query in queries
        ]
        self.store = Mock()
        self.store.save_batch.side_effect = lambda records: records
        self.publisher = Mock()
        self.service = AnalyticsService(self.selector, self.source, self.store, self.publisher)

    def _find(self, patient_id):
        answer = self.models[patient_id]
        if isinstance(answer, Exception):
            raise answer
        return answer

    def predict(self, *patients):
        return self.service.predict_values_batch([message(patient) for patient in patients])


def test_each_patient_gets_the_prediction_of_their_own_model():
    setup = Setup({"marta": ("modelo-2", fake_model(153.2)), "luis": ("modelo-1", fake_model(153.5))})
    before = datetime.now(timezone.utc).replace(tzinfo=None)

    saved = setup.predict("marta", "luis")

    assert [(r.patient_id, r.study_id, r.model_name, r.predicted_value) for r in saved] == [
        ("marta", "estudio", "modelo-2", 153.2),
        ("luis", "estudio", "modelo-1", 153.5),
    ]
    assert all(timedelta(0) <= r.predicted_at - before - timedelta(minutes=60) < timedelta(seconds=5) for r in saved)
    assert [call.args[0] for call in setup.publisher.publish.call_args_list] == saved


def test_model_receives_the_readings_from_oldest_to_newest_whatever_the_order_they_arrive_in():
    model = fake_model(153.5)
    setup = Setup({"luis": ("modelo-1", model)})
    setup.source.search_data_batch.side_effect = lambda _: [DataSearchResponse(data=every_quarter(RISING)[::-1])]
    setup.predict("luis")
    model.predict.assert_called_once_with(RISING)


def test_each_model_says_how_many_readings_it_needs():
    setup = Setup(
        {"marta": ("modelo-3", fake_model(120, window_length=12)), "luis": ("modelo-1", fake_model(153.5))},
        {"marta": [100] * 12},
    )
    assert len(setup.predict("marta", "luis")) == 2
    twelve, eight = setup.source.search_data_batch.call_args.args[0]
    assert (twelve.patient_id, twelve.limit, twelve.end_date - twelve.start_date) == ("marta", 12, timedelta(hours=3))
    assert (eight.patient_id, eight.limit, eight.end_date - eight.start_date) == ("luis", 8, timedelta(hours=2))


def test_several_messages_of_one_patient_make_one_prediction():
    setup = Setup({"luis": ("modelo-1", fake_model(153.5))})
    assert len(setup.predict("luis", "luis", "luis")) == 1
    setup.selector.find_model.assert_called_once_with("luis")


def test_patient_without_model_has_no_prediction_and_the_others_do():
    setup = Setup({"marta": None, "luis": ("modelo-1", fake_model(153.5))})
    assert [r.patient_id for r in setup.predict("marta", "luis")] == ["luis"]


def test_nothing_is_asked_for_or_saved_if_nobody_has_a_model():
    setup = Setup({"marta": None})
    assert setup.predict("marta") == []
    setup.source.search_data_batch.assert_not_called()
    setup.store.save_batch.assert_not_called()


def test_if_the_selector_stops_answering_the_rest_wait_for_their_next_reading(caplog):
    setup = Setup({
        "luis": ("modelo-1", fake_model(153.5)),
        "marta": ModelSelectorUnavailable("contesta 503"),
        "julia": ("modelo-2", fake_model(153.2)),
    })
    assert [r.patient_id for r in setup.predict("luis", "marta", "julia")] == ["luis"]
    assert setup.selector.find_model.call_count == 2  # por «julia» ya no se pregunta
    assert [r.message for r in caplog.records] == [
        "El selector no contesta (contesta 503): 2 pacientes sin predicción nueva"
    ]


def test_logs_never_say_which_model_a_patient_uses(caplog):
    caplog.set_level(logging.DEBUG)
    broken = fake_model(None)
    broken.predict.side_effect = ValueError("El modelo no ha dado un número")
    setup = Setup({"marta": ("modelo-2", broken), "luis": ("modelo-1", fake_model(153.5)), "julia": ModelSelectorUnavailable("x")})
    setup.predict("marta", "luis", "julia")
    assert caplog.text != ""
    assert not any(word in caplog.text for word in ("marta", "luis", "julia", "modelo-1", "modelo-2"))


def test_reading_that_spoils_one_prediction_does_not_stop_the_others():
    broken = fake_model(None)
    broken.predict.side_effect = ValueError("El modelo no ha dado un número")
    setup = Setup({"marta": ("modelo-2", broken), "luis": ("modelo-1", fake_model(153.5))})
    assert [r.patient_id for r in setup.predict("marta", "luis")] == ["luis"]


def test_patient_with_too_few_readings_has_no_prediction():
    setup = Setup({"luis": ("modelo-1", fake_model(153.5))}, {"luis": RISING[1:]})
    assert setup.predict("luis") == []
    setup.store.save_batch.assert_not_called()


def test_only_what_has_been_saved_is_sent_to_recommendation():
    setup = Setup({"luis": ("modelo-1", fake_model(200))})
    setup.store.save_batch.side_effect = lambda _: []
    assert setup.predict("luis") == []
    setup.publisher.publish.assert_not_called()


def test_store_error_reaches_whoever_can_retry():
    setup = Setup({"luis": ("modelo-1", fake_model(200))})
    setup.store.save_batch.side_effect = AnalyticsStoreUnavailable("no contesta")
    with pytest.raises(AnalyticsStoreUnavailable):
        setup.predict("luis")
    setup.publisher.publish.assert_not_called()


def test_no_messages_do_nothing():
    assert Setup({}).predict() == []


def test_search_returns_what_the_store_has():
    setup = Setup({})
    assert setup.service.get_analytics_data("criterios") is setup.store.fetch.return_value
    setup.store.fetch.assert_called_once_with("criterios")


def test_latest_readings_are_the_newest_ones():
    assert latest_readings(every_quarter([90, 95, *RISING]), 8) == RISING


@pytest.mark.parametrize("missing", [1, 4, 7])
def test_gap_between_readings_gives_none(missing):
    """Nueve lecturas en las que falta una: hay ocho, pero no son seguidas."""
    records = every_quarter([*RISING, 158])
    del records[missing]
    assert latest_readings(records, 8) is None


def test_reading_without_value_counts_as_missing():
    assert latest_readings(every_quarter([*RISING[:3], None, *RISING[4:]]), 8) is None
