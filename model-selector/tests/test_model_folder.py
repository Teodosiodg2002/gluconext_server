# TFM (US #7, tarea #9): tests de la carpeta de los modelos. Todos los modelos son inventados.
import hashlib
import json
import logging
from datetime import date

import pytest

from infrastructure.model_folder import open_folder

FOR_WOMEN = [{"key": "sex", "op": "eq", "value": "female"}]
FOR_MEN = [{"key": "sex", "op": "eq", "value": "male"}]


def add_model(folder, name, conditions=(), created="2026-10-01", **execution):
    """Pone en la carpeta un modelo con su ficha completa. Los argumentos cambian o estropean la ficha."""
    model_folder = folder / name
    model_folder.mkdir()
    contents = f"pesos inventados de {name}".encode()
    (model_folder / "pesos.h5").write_bytes(contents)
    card = {
        "dateCreated": created,
        "gluconext": {
            "execution": {
                "file": "pesos.h5",
                "sha256": hashlib.sha256(contents).hexdigest(),
                "savedAs": "weights",
                "inputVariables": ["glucose"],
                "inputOrder": "oldest-first",
                "windowLength": 8,
                "intervalMinutes": 15,
                "normalization": "none",
                "horizonSteps": 4,
            }
            | execution,
            "context": {"conditions": conditions},
        },
    }
    (model_folder / "ficha.json").write_text(json.dumps(card), encoding="utf-8")
    return model_folder


@pytest.fixture(autouse=True)
def _all_notices(caplog):
    caplog.set_level(logging.INFO)


def _reason(folder, caplog):
    """Abre una carpeta con un solo modelo que no se puede admitir y devuelve el motivo que se escribe."""
    assert open_folder(folder) == []
    return caplog.messages[0].removeprefix("modelo-1 no se admite: ")


def test_complete_model_is_admitted_with_its_file_and_instructions(tmp_path, caplog):
    add_model(tmp_path, "modelo-1")
    [model] = open_folder(tmp_path)
    assert (model.name, model.created, model.sex) == ("modelo-1", date(2026, 10, 1), None)
    assert model.file.read_bytes() == b"pesos inventados de modelo-1"
    assert (model.instructions["windowLength"], model.instructions["inputOrder"]) == (8, "oldest-first")
    assert caplog.messages == ["modelo-1 se admite"]


@pytest.mark.parametrize("conditions, sex", [([], None), (FOR_WOMEN, "female"), (FOR_MEN, "male")])
def test_the_card_says_who_the_model_is_for_but_the_instructions_do_not(tmp_path, conditions, sex):
    add_model(tmp_path, "modelo-1", conditions)
    [model] = open_folder(tmp_path)
    assert model.sex == sex
    assert "male" not in json.dumps(model.instructions)


@pytest.mark.parametrize("field", [
    "file", "sha256", "savedAs", "inputVariables", "inputOrder",
    "windowLength", "intervalMinutes", "normalization", "horizonSteps",
])
def test_every_instruction_is_required(tmp_path, caplog, field):
    add_model(tmp_path, "modelo-1", **{field: None})
    assert _reason(tmp_path, caplog) == f"en su ficha falta o no vale {field}"


@pytest.mark.parametrize("field, value", [
    ("savedAs", "weights | full"),  # así viene en la plantilla, sin elegir
    ("inputOrder", "oldest-first | newest-first"),
    ("inputVariables", []),
    ("windowLength", "8"),
    ("windowLength", True),
    ("intervalMinutes", 0),
    ("normalization", " "),
])
def test_instruction_that_says_nothing_is_rejected(tmp_path, caplog, field, value):
    add_model(tmp_path, "modelo-1", **{field: value})
    assert _reason(tmp_path, caplog) == f"en su ficha falta o no vale {field}"


def test_the_notice_names_everything_that_is_wrong(tmp_path, caplog):
    add_model(tmp_path, "modelo-1", windowLength=None, savedAs="")
    assert _reason(tmp_path, caplog) == "en su ficha falta o no vale savedAs, windowLength"


def test_model_without_card_is_rejected(tmp_path, caplog):
    (add_model(tmp_path, "modelo-1") / "ficha.json").unlink()
    assert _reason(tmp_path, caplog) == "no tiene ficha (ficha.json)"


@pytest.mark.parametrize("contents", [b"{", b"\xff"])
def test_unreadable_card_is_rejected(tmp_path, caplog, contents):
    (add_model(tmp_path, "modelo-1") / "ficha.json").write_bytes(contents)
    assert _reason(tmp_path, caplog) == "su ficha (ficha.json) no se puede leer"


@pytest.mark.parametrize("contents", ["[]", "null", "{}", '{"gluconext": []}', '{"gluconext": {"execution": "ocho"}}'])
def test_card_without_instructions_is_rejected(tmp_path, caplog, contents):
    (add_model(tmp_path, "modelo-1") / "ficha.json").write_text(contents, encoding="utf-8")
    assert _reason(tmp_path, caplog).startswith("en su ficha falta o no vale file, sha256")


def test_model_without_its_file_is_rejected(tmp_path, caplog):
    (add_model(tmp_path, "modelo-1") / "pesos.h5").unlink()
    assert _reason(tmp_path, caplog) == "no está su fichero (pesos.h5) o no se puede leer"


def test_changed_file_is_rejected(tmp_path, caplog):
    (add_model(tmp_path, "modelo-1") / "pesos.h5").write_bytes(b"otros pesos")
    assert _reason(tmp_path, caplog) == "su fichero (pesos.h5) no es el que describe la ficha"


def test_file_of_another_model_is_rejected(tmp_path, caplog):
    fingerprint = hashlib.sha256((add_model(tmp_path, "modelo-1") / "pesos.h5").read_bytes()).hexdigest()
    add_model(tmp_path, "modelo-2", file="../modelo-1/pesos.h5", sha256=fingerprint)
    assert [model.name for model in open_folder(tmp_path)] == ["modelo-1"]
    assert caplog.messages[1] == "modelo-2 no se admite: su fichero tiene que estar en su misma carpeta"


@pytest.mark.parametrize("conditions", [
    None,  # no dice para quién es: no se puede dar por general
    [{"key": "sex", "op": "eq", "value": "mujer"}],
    [{"key": "sex", "op": "ne", "value": "male"}],
    [{"key": "age", "op": "eq", "value": "female"}],
    FOR_WOMEN + FOR_MEN,
])
def test_model_for_an_unknown_patient_is_rejected(tmp_path, caplog, conditions):
    add_model(tmp_path, "modelo-1", conditions)
    assert _reason(tmp_path, caplog) == "no se entiende para quién es (gluconext.context.conditions)"


@pytest.mark.parametrize("created", [None, "", "16/12/2026", "2026-13-01"])
def test_model_without_a_valid_date_is_rejected(tmp_path, caplog, created):
    add_model(tmp_path, "modelo-1", created=created)
    assert _reason(tmp_path, caplog) == "en su ficha falta o no vale dateCreated (AAAA-MM-DD)"


def test_notice_when_the_general_model_is_missing(tmp_path, caplog):
    add_model(tmp_path, "modelo-2", FOR_WOMEN)
    open_folder(tmp_path)
    assert caplog.messages[0] == "modelo-2 se admite"
    assert caplog.messages[1].startswith("falta el modelo general")


def test_a_rejected_model_does_not_stop_the_rest(tmp_path):
    (add_model(tmp_path, "modelo-1") / "ficha.json").unlink()
    add_model(tmp_path, "modelo-2")
    assert [model.name for model in open_folder(tmp_path)] == ["modelo-2"]


def test_loose_files_are_not_models(tmp_path, caplog):
    (tmp_path / "leeme.txt").write_text("esto no es un modelo", encoding="utf-8")
    add_model(tmp_path, "modelo-1")
    open_folder(tmp_path)
    assert caplog.messages == ["modelo-1 se admite"]


def test_fingerprint_in_capital_letters_is_the_same(tmp_path):
    # Windows la escribe en mayúsculas (Get-FileHash).
    fingerprint = hashlib.sha256(b"pesos inventados de modelo-1").hexdigest().upper()
    add_model(tmp_path, "modelo-1", sha256=fingerprint)
    assert len(open_folder(tmp_path)) == 1
