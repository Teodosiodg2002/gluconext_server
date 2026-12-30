# TFM (US #7, tarea #10): la consulta de verdad, contra un PostgreSQL vacío con la tabla de CARP. Necesita Docker.
# Los pacientes son inventados. La forma de la ficha es la de CARP 1.2.1, la versión que usa GlucoNext.
import json

import pytest

pytest.importorskip("testcontainers")

from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError
from testcontainers.postgres import PostgresContainer

from infrastructure.carp_participants import CarpConfig, CarpParticipants, connect

pytestmark = pytest.mark.integration

PATIENT = "11111111-1111-4111-8111-111111111111"
ANOTHER = "22222222-2222-4222-8222-222222222222"
SEX = "dk.cachet.carp.input.sex"


def _docker_available() -> bool:
    try:
        import docker

        docker.from_env().ping()
        return True
    except Exception:
        return False


@pytest.fixture(scope="module")
def database():
    if not _docker_available():
        pytest.skip("Docker no está disponible para Testcontainers")
    with PostgresContainer("postgres:17-alpine") as postgres:
        engine = create_engine(postgres.get_connection_url())
        with engine.begin() as connection:
            connection.execute(text("CREATE TABLE participant_groups (id serial, snapshot jsonb)"))
        yield postgres, engine


@pytest.fixture
def participants(database):
    postgres, engine = database
    with engine.begin() as connection:
        connection.execute(text("TRUNCATE participant_groups"))
    return CarpParticipants(connect(CarpConfig(
        db_user=postgres.username,
        db_password=postgres.password,
        db_host=postgres.get_container_host_ip(),
        db_port=postgres.get_exposed_port(5432),
        db_name=postgres.dbname,
    )))


def _answer(value):
    return {SEX: value and {"__type": SEX, "value": value}}


def _add_group(database, people=(PATIENT,), common=None, roles=None):
    """Un estudio en CARP. common y roles son las dos maneras de guardar la respuesta."""
    snapshot = {
        "participations": [
            {
                "participation": {"participantId": account, "id": account},
                "assignedPrimaryDeviceRoleNames": ["Smartphone"],
                "accountId": account,
                "invitation": {"name": "Prueba de lecturas"},
            }
            for account in people
        ],
        "commonData": common or {},
        "roleData": roles or [],
    }
    with database[1].begin() as connection:
        connection.execute(
            text("INSERT INTO participant_groups (snapshot) VALUES (CAST(:snapshot AS jsonb))"),
            {"snapshot": json.dumps(snapshot)},
        )


def test_answer_of_a_participant_with_a_role(database, participants):
    _add_group(database, roles=[{"roleName": "Participant", "data": _answer("Female")}])
    assert participants.find_sex(PATIENT) == "female"


def test_answer_common_to_the_whole_study(database, participants):
    _add_group(database, common=_answer("Male"))
    assert participants.find_sex(PATIENT) == "male"


def test_question_without_an_answer(database, participants):
    _add_group(database, common=_answer(None), roles=[{"roleName": "Participant", "data": _answer(None)}])
    assert participants.find_sex(PATIENT) is None


def test_study_that_does_not_ask(database, participants):
    _add_group(database)
    assert participants.find_sex(PATIENT) is None


def test_only_the_answer_of_that_patient_counts(database, participants):
    _add_group(database, people=[ANOTHER], common=_answer("Male"))
    _add_group(database, people=[PATIENT, ANOTHER], common=_answer("Male"))
    _add_group(database, common=_answer("Female"))
    assert participants.find_sex(PATIENT) == "female"


def test_the_connection_cannot_write(database, participants):
    _add_group(database, common=_answer("Female"))
    with participants._engine.connect() as connection, pytest.raises(SQLAlchemyError, match="read-only"):
        connection.execute(text("DELETE FROM participant_groups"))
    assert participants.find_sex(PATIENT) == "female"
