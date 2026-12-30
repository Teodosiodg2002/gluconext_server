# TFM (US #7, tarea #11): tests de preguntar al selector y abrir su modelo. El selector es de mentira.
import hashlib
import json

import httpx
import keras
import numpy as np
import pytest
from keras import layers

from domain.exceptions import ModelSelectorUnavailable
from infrastructure.adapter.out.http.model_selector_http import ModelSelectorHttp


def make_file(folder, bias):
    network = keras.Sequential([keras.Input((8,)), layers.Dense(1)])
    network.set_weights([np.zeros((8, 1)), np.array([float(bias)])])
    network.save(folder / "modelo.h5")
    return (folder / "modelo.h5").read_bytes()


def card(file, **changes):
    return {
        "sha256": hashlib.sha256(file).hexdigest(), "savedAs": "full", "inputVariables": ["glucose"],
        "inputOrder": "oldest-first", "windowLength": 8, "intervalMinutes": 15, "normalization": "none",
        "horizonSteps": 4,
    } | changes


class FakeSelector:
    """Contesta como el de verdad y apunta lo que le piden."""

    def __init__(self, name="modelo-1", file=b"", instructions=None):
        self.model = {"name": name, "instructions": instructions}
        self.file = file
        self.asked = []
        self.fails = {}  # dirección -> código de error o excepción

    def __call__(self, request):
        path = request.url.path
        self.asked.append((request.method, request.url.raw_path.decode(), request.content))
        failure = self.fails.get(path)
        if isinstance(failure, Exception):
            raise failure
        if failure:
            return httpx.Response(failure)
        if path == "/api/model-queries":
            return httpx.Response(200, json={"model": self.model})
        return httpx.Response(200, content=self.file)

    def downloads(self):
        return [path for method, path, _ in self.asked if method == "GET"]


def connect(selector):
    return ModelSelectorHttp(httpx.Client(transport=httpx.MockTransport(selector), base_url="http://selector"))


@pytest.fixture
def selector(tmp_path):
    file = make_file(tmp_path, bias=120)
    return FakeSelector(file=file, instructions=card(file))


def test_finds_the_model_and_opens_it(selector):
    name, model = connect(selector).find_model("paciente-1")
    assert (name, model.window_length, model.predict([100] * 8)) == ("modelo-1", 8, 120)


def test_the_selector_is_only_told_which_patient_it_is(selector):
    connect(selector).find_model("paciente-1")
    method, path, body = selector.asked[0]
    assert (method, path, json.loads(body)) == ("POST", "/api/model-queries", {"patientId": "paciente-1"})


def test_model_is_downloaded_and_opened_only_once(selector):
    models = connect(selector)
    first, second = models.find_model("paciente-1"), models.find_model("paciente-2")
    assert first[1] is second[1]
    assert selector.downloads() == ["/api/models/modelo-1/file"]


def test_changed_model_is_opened_again(selector, tmp_path):
    models = connect(selector)
    models.find_model("paciente-1")
    selector.file = make_file(tmp_path, bias=90)
    selector.model = {"name": "modelo-1", "instructions": card(selector.file)}
    assert models.find_model("paciente-1")[1].predict([100] * 8) == 90


def test_corrected_card_is_used_even_if_the_file_is_the_same(selector):
    models = connect(selector)
    models.find_model("paciente-1")
    selector.model = {"name": "modelo-1", "instructions": card(selector.file, horizonSteps=2)}
    assert models.find_model("paciente-1")[1].minutes_ahead == 30


def test_patient_without_model(selector):
    selector.model = None
    assert connect(selector).find_model("paciente-1") is None
    assert selector.downloads() == []


def test_unusable_model_is_reported_once_and_not_downloaded_again(selector, caplog):
    selector.model["instructions"]["inputVariables"] = ["glucose", "insulin"]
    models = connect(selector)
    assert [models.find_model(f"paciente-{i}") for i in range(3)] == [None] * 3
    assert len(selector.downloads()) == 1
    warnings = [record.getMessage() for record in caplog.records if record.name.endswith("model_selector_http")]
    assert warnings == [
        "modelo-1 no se puede usar: pide otros datos además de la glucosa. No habrá predicciones con él"
    ]


def test_file_changed_on_the_way_is_not_used(selector):
    selector.file = selector.file[:-1] + bytes([selector.file[-1] ^ 1])
    assert connect(selector).find_model("paciente-1") is None


@pytest.mark.parametrize("path", ["/api/model-queries", "/api/models/modelo-1/file"])
@pytest.mark.parametrize(
    ("failure", "reason"),
    [(503, "contesta 503"), (httpx.ConnectError("no hay nadie"), "ConnectError"), (httpx.ReadTimeout("tarda"), "ReadTimeout")],
)
def test_selector_that_does_not_answer_is_not_a_patient_without_model(selector, path, failure, reason):
    models = connect(selector)
    selector.fails[path] = failure
    with pytest.raises(ModelSelectorUnavailable, match=reason) as error:
        models.find_model("paciente-1")
    assert "paciente-1" not in str(error.value) and "modelo-1" not in str(error.value)
    # Cuando vuelve, sigue como si nada.
    selector.fails.clear()
    assert models.find_model("paciente-1")[0] == "modelo-1"


def test_strange_name_does_not_change_the_address(selector):
    selector.model["name"] = "../otro modelo"
    connect(selector).find_model("paciente-1")
    assert selector.downloads() == ["/api/models/..%2Fotro%20modelo/file"]


def test_address_comes_from_the_environment(monkeypatch):
    monkeypatch.setenv("MODEL_SELECTOR_HOST", "model-selector")
    monkeypatch.setenv("MODEL_SELECTOR_PORT", "6012")
    models = ModelSelectorHttp()
    assert str(models._client.base_url) == "http://model-selector:6012"
    models.close()
    assert models._client.is_closed
