# TFM (US #7, tarea #10): tests de la búsqueda en CARP, con sus respuestas ya leídas.
# La consulta se prueba contra una base de datos de verdad en integration/.
from unittest.mock import MagicMock

import pytest
from pydantic import ValidationError
from sqlalchemy.exc import OperationalError

from infrastructure.carp_participants import CarpConfig, CarpParticipants, CarpUnavailable, connect

PATIENT = "11111111-1111-4111-8111-111111111111"


def _config(**changes):
    values = {"db_user": "u", "db_password": "p@ss:/w", "db_host": "127.0.0.1", "db_port": 1, "db_name": "carp"}
    return CarpConfig(**values | changes)


def _participants(groups):
    engine = MagicMock()
    engine.connect.return_value.__enter__.return_value.execute.return_value.all.return_value = groups
    return CarpParticipants(engine)


# Cada grupo es un estudio del paciente: cuántas personas hay y qué se ha contestado.
@pytest.mark.parametrize("groups, sex", [
    pytest.param([(1, ["Female"])], "female", id="mujer"),
    pytest.param([(1, ["Male"])], "male", id="hombre"),
    pytest.param([(1, ["Intersex"])], None, id="sin modelo para esa respuesta"),
    pytest.param([(1, [])], None, id="nadie ha contestado"),
    pytest.param([], None, id="no está en CARP"),
    pytest.param([(1, ["Female"]), (1, [])], "female", id="dos estudios y solo uno lo pregunta"),
    pytest.param([(1, ["Female"]), (1, ["Female"])], "female", id="dos estudios que dicen lo mismo"),
    pytest.param([(1, ["Female"]), (1, ["Male"])], None, id="dos estudios que se contradicen"),
    pytest.param([(2, ["Female"])], None, id="dos personas en el grupo: no se sabe de quién es"),
    pytest.param([(2, ["Male"]), (1, ["Female"])], "female", id="cuenta solo el grupo en el que está solo"),
])
def test_find_sex(groups, sex):
    assert _participants(groups).find_sex(PATIENT) == sex


def test_a_failure_is_not_the_same_as_not_knowing():
    engine = MagicMock()
    engine.connect.side_effect = OperationalError("SELECT", {"patient_id": PATIENT}, Exception(PATIENT))
    with pytest.raises(CarpUnavailable) as failure:
        CarpParticipants(engine).find_sex(PATIENT)
    assert str(failure.value) == "OperationalError"  # sin decir por quién se preguntaba


def test_carp_switched_off():
    with pytest.raises(CarpUnavailable):
        CarpParticipants(connect(_config())).find_sex(PATIENT)


def test_the_connection_hides_the_password_and_the_patient():
    engine = connect(_config())
    assert engine.url.password == "p@ss:/w"
    assert "p@ss" not in repr(engine.url)
    assert engine.hide_parameters


def test_a_missing_setting_does_not_show_the_password(monkeypatch):
    for name in ("DB_USER", "DB_HOST", "DB_PORT", "DB_NAME"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("DB_PASSWORD", "secreta")
    with pytest.raises(ValidationError) as failure:
        CarpConfig()
    assert "db_name" in str(failure.value)
    assert "secreta" not in str(failure.value)
