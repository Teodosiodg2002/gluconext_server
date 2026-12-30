# TFM (US #7, tarea #9): tests de las reglas del selector, con los siete casos aprobados en la tarea.
import logging
from datetime import date
from pathlib import Path

import pytest

from domain.model_selection import Model, select_model
from infrastructure.model_folder import open_folder
from test_model_folder import FOR_WOMEN, add_model


def general(folder):
    add_model(folder, "modelo-1", created="2026-10-01")


def female(folder):
    add_model(folder, "modelo-2", FOR_WOMEN, created="2026-11-01")


def newer_female(folder):
    add_model(folder, "modelo-3", FOR_WOMEN, created="2026-12-01")


def female_without_card(folder):
    (add_model(folder, "modelo-4", FOR_WOMEN) / "ficha.json").unlink()


# Sexo del paciente, modelos en la carpeta, lo que responde y lo que avisa al abrirla.
SEVEN_CASES = {
    "1, no se sabe": (None, [general, female], "modelo-1", None),
    "2, mujer": ("female", [general, female], "modelo-2", None),
    "3, hombre": ("male", [general, female], "modelo-1", None),
    "4, mujer y solo el general": ("female", [general], "modelo-1", None),
    "5, mujer y un femenino sin ficha": ("female", [general, female_without_card], "modelo-1", "modelo-4 no se admite"),
    "6, no se sabe y solo el femenino": (None, [female], None, "falta el modelo general"),
    "7, mujer y dos femeninos": ("female", [general, female, newer_female], "modelo-3", None),
}


@pytest.mark.parametrize("sex, in_folder, expected, notice", SEVEN_CASES.values(), ids=SEVEN_CASES)
def test_seven_cases(tmp_path, caplog, sex, in_folder, expected, notice):
    for add in in_folder:
        add(tmp_path)
    model = select_model(open_folder(tmp_path), sex)
    assert (model.name if model else None) == expected
    warnings = [record.getMessage() for record in caplog.records if record.levelno == logging.WARNING]
    assert len(warnings) == (1 if notice else 0)
    assert all(warning.startswith(notice) for warning in warnings)


def _model(name, sex, created):
    return Model(name=name, file=Path("pesos.h5"), instructions={}, created=date.fromisoformat(created), sex=sex)


def test_the_date_in_the_card_decides_and_not_the_name():
    models = [_model("modelo-2", "female", "2026-12-01"), _model("modelo-3", "female", "2026-11-01")]
    assert select_model(models, "female").name == "modelo-2"


def test_a_newer_general_model_does_not_replace_the_one_for_the_patient():
    models = [_model("modelo-1", None, "2026-12-01"), _model("modelo-2", "female", "2026-11-01")]
    assert select_model(models, "female").name == "modelo-2"


def test_the_newest_general_model_wins_too():
    models = [_model("modelo-1", None, "2026-12-01"), _model("modelo-2", None, "2026-11-01")]
    assert select_model(models, None).name == "modelo-1"


def test_with_the_same_date_the_answer_does_not_depend_on_the_order():
    models = [_model("modelo-2", "female", "2026-11-01"), _model("modelo-3", "female", "2026-11-01")]
    assert select_model(models, "female") == select_model(models[::-1], "female")


def test_a_model_for_men_needs_no_new_code():
    models = [_model("modelo-1", None, "2026-10-01"), _model("modelo-5", "male", "2026-11-01")]
    assert [select_model(models, sex).name for sex in ("male", "female", None)] == ["modelo-5", "modelo-1", "modelo-1"]


def test_choosing_writes_nothing(caplog):
    caplog.set_level(logging.DEBUG)
    select_model([_model("modelo-2", "female", "2026-11-01")], "female")
    select_model([], None)
    assert caplog.records == []
