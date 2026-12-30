# TFM (US #7, tarea #10): tests de las dos preguntas que contesta el selector. Todos los modelos son inventados.
import hashlib
import logging
from unittest.mock import Mock, patch

import pytest
from fastapi.testclient import TestClient

import main
from infrastructure.carp_participants import CarpUnavailable
from test_model_folder import FOR_WOMEN, add_model

PATIENT = "11111111-1111-4111-8111-111111111111"


@pytest.fixture
def folder(tmp_path):
    add_model(tmp_path, "modelo-1")
    add_model(tmp_path, "modelo-2", FOR_WOMEN)
    return tmp_path


def _client(folder, sex=None, **find_sex):
    return TestClient(main.build_app(folder, Mock(find_sex=Mock(return_value=sex, **find_sex))))


def _ask(client):
    return client.post("/api/model-queries", json={"patientId": PATIENT})


@pytest.mark.parametrize("sex, name", [("female", "modelo-2"), ("male", "modelo-1"), (None, "modelo-1")])
def test_answers_with_the_model_and_how_to_use_it(folder, sex, name):
    response = _ask(_client(folder, sex))
    assert response.status_code == 200
    assert response.json() == {"model": {"name": name, "instructions": {
        "sha256": hashlib.sha256(f"pesos inventados de {name}".encode()).hexdigest(),
        "savedAs": "weights",
        "inputVariables": ["glucose"],
        "inputOrder": "oldest-first",
        "windowLength": 8,
        "intervalMinutes": 15,
        "normalization": "none",
        "horizonSteps": 4,
    }}}


def test_the_answer_does_not_say_who_the_model_is_for(tmp_path):
    # Aunque se escape en el nombre del fichero o en un campo de más, no sale del selector.
    model_folder = add_model(tmp_path, "modelo-1", file="female.h5", note="male")
    (model_folder / "pesos.h5").rename(model_folder / "female.h5")
    response = _ask(_client(tmp_path))
    assert response.json()["model"]["name"] == "modelo-1"
    assert "male" not in response.text


def test_no_model_for_the_patient(tmp_path):
    assert _ask(_client(tmp_path)).json() == {"model": None}


def test_asks_carp_for_that_patient(folder):
    participants = Mock(find_sex=Mock(return_value=None))
    _ask(TestClient(main.build_app(folder, participants)))
    participants.find_sex.assert_called_once_with(PATIENT)


def test_if_carp_fails_it_warns_and_does_not_choose(folder, caplog):
    response = _ask(_client(folder, side_effect=CarpUnavailable("OperationalError")))
    assert (response.status_code, response.json()) == (503, {"detail": "CARP no contesta"})
    [warning] = [record.getMessage() for record in caplog.records if record.levelno == logging.WARNING]
    assert warning == "CARP no contesta (OperationalError): una pregunta se queda sin modelo"


def test_a_question_leaves_nothing_written(folder, caplog):
    client = _client(folder, "female")
    caplog.set_level(logging.DEBUG)
    caplog.clear()
    _ask(client)
    client.get("/api/models/modelo-2/file")
    # El cliente de pruebas apunta sus propias llamadas; lo que cuenta es lo que escribe el selector.
    assert [r.getMessage() for r in caplog.records if not r.name.startswith(("httpx", "httpcore", "asyncio"))] == []


def test_the_folder_is_opened_only_once(folder):
    client = _client(folder, "female")
    add_model(folder, "modelo-3", FOR_WOMEN, created="2026-12-01")
    assert _ask(client).json()["model"]["name"] == "modelo-2"


def test_gives_the_file_of_a_model_without_its_real_name(folder):
    response = _client(folder).get("/api/models/modelo-2/file")
    assert response.content == b"pesos inventados de modelo-2"
    assert "pesos.h5" not in str(response.headers)


@pytest.mark.parametrize("name", ["modelo-9", "ficha.json", "..", "%2E%2E%2Fmodelo-1", "modelo-1%2Fficha.json"])
def test_gives_nothing_that_is_not_a_model(folder, name):
    assert _client(folder).get(f"/api/models/{name}/file").status_code == 404


def test_a_rejected_model_is_not_given(folder):
    (folder / "modelo-2" / "pesos.h5").write_bytes(b"otros pesos")
    assert _client(folder).get("/api/models/modelo-2/file").status_code == 404


def test_starts_with_its_folder_and_without_a_line_for_each_question(folder, monkeypatch):
    for name, value in {"USER": "u", "PASSWORD": "p", "HOST": "127.0.0.1", "PORT": "1", "NAME": "carp"}.items():
        monkeypatch.setenv(f"DB_{name}", value)
    monkeypatch.setattr(main, "FOLDER", folder)
    with patch("main.uvicorn.run") as run:
        main.main()
    app, options = run.call_args.args[0], run.call_args.kwargs
    assert options["access_log"] is False
    assert TestClient(app).get("/api/models/modelo-1/file").status_code == 200
    assert _ask(TestClient(app)).status_code == 503  # CARP está apagado
