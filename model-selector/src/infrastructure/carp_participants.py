# TFM (US #7, tarea #10): busca en CARP el sexo del paciente, en su ficha de participante.
# Solo lee, trae solo la respuesta a esa pregunta y no deja escrito por quién se ha preguntado.
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import URL, Engine, create_engine, text
from sqlalchemy.exc import SQLAlchemyError

# Lo que se puede contestar en CARP. Hay otra respuesta, «Intersex», pero ningún modelo para ella.
ANSWERS = {"Female": "female", "Male": "male"}

# Una fila por cada estudio del paciente: cuántas personas hay en su grupo y qué se ha contestado.
# CARP guarda la respuesta en commonData si la pregunta es para todos, y en roleData si es para un papel concreto.
QUERY = text("""
    SELECT jsonb_array_length(snapshot -> 'participations') AS people,
           jsonb_path_query_array(snapshot, '$.commonData."dk.cachet.carp.input.sex".value')
               || jsonb_path_query_array(snapshot, '$.roleData[*].data."dk.cachet.carp.input.sex".value') AS answers
    FROM participant_groups
    WHERE snapshot -> 'participations' @> jsonb_build_array(jsonb_build_object('accountId', CAST(:patient_id AS text)))
""")


class CarpUnavailable(Exception):
    """CARP no contesta. No es lo mismo que no saber el sexo del paciente."""


class CarpConfig(BaseSettings):
    # Si falta un dato, el error no enseña los demás: uno es la contraseña.
    model_config = SettingsConfigDict(hide_input_in_errors=True)

    db_user: str
    db_password: str
    db_host: str
    db_port: int
    db_name: str


def connect(config: CarpConfig) -> Engine:
    """La base de datos de CARP, abierta solo para leer. Sus errores no dicen a qué paciente se buscaba."""
    url = URL.create(
        "postgresql+psycopg2",
        username=config.db_user,
        password=config.db_password,
        host=config.db_host,
        port=config.db_port,
        database=config.db_name,
    )
    return create_engine(
        url,
        hide_parameters=True,
        connect_args={"connect_timeout": 5, "options": "-c default_transaction_read_only=on"},
    )


class CarpParticipants:
    def __init__(self, engine: Engine):
        self._engine = engine

    def find_sex(self, patient_id: str) -> str | None:
        """«female», «male» o None si no se sabe."""
        try:
            with self._engine.connect() as connection:
                groups = connection.execute(QUERY, {"patient_id": patient_id}).all()
        except SQLAlchemyError as error:
            raise CarpUnavailable(type(error).__name__) from None
        # En un grupo de varias personas no se sabe de quién es la respuesta.
        given = {answer for people, answers in groups if people == 1 for answer in answers}
        return ANSWERS.get(given.pop()) if len(given) == 1 else None
