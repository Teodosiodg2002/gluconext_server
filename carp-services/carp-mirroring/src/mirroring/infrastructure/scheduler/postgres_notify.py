import logging
import select as select_stdlib
from typing import Any
from urllib.parse import quote_plus

import psycopg2

from mirroring.domain.exceptions import SourcePostgresUnavailable
from mirroring.infrastructure.out.config import CarpDatabaseSettings

logger = logging.getLogger(__name__)

LISTEN_TIMEOUT = 30
CONNECT_TIMEOUT = 20
TABLE_NAME = "data_stream_sequence"

def _get_psycopg2_uri(settings: CarpDatabaseSettings) -> str:
    user = quote_plus(settings.db_user)
    password = quote_plus(settings.db_password)
    return (
        f"postgresql://{user}:{password}@{settings.db_host}:"
        f"{settings.db_port}/{settings.db_name}"
    )


def connect_db(settings: CarpDatabaseSettings):
    try:
        conn = psycopg2.connect(
            _get_psycopg2_uri(settings), connect_timeout=CONNECT_TIMEOUT
        )
        logger.info("postgres connected host=%s db=%s", settings.db_host, settings.db_name)
        return conn
    except psycopg2.Error as exc:
        logger.error("postgres connection rejected: %s", exc)
        raise SourcePostgresUnavailable(
            "No se pudo conectar a Postgres CARP (LISTEN)"
        ) from exc


def ensure_listen_connection(
    settings: CarpDatabaseSettings, conn: Any | None
) -> Any:
    """Reutiliza la sesión si sigue abierta; si no, conecta y ejecuta LISTEN."""
    if conn is not None and not conn.closed:
        return conn
    new_conn = connect_db(settings)
    listen_table_changes(new_conn)
    return new_conn


def wait_for_notify(conn) -> None:
    logger.debug("listen notify (timeout=%ss)", LISTEN_TIMEOUT)
    try:
        if select_stdlib.select([conn], [], [], LISTEN_TIMEOUT) == ([], [], []):
            logger.debug("notify timeout, checking changes")
        else:
            conn.poll()
    except psycopg2.Error as exc:
        raise SourcePostgresUnavailable(
            "Error esperando NOTIFY en la sesión LISTEN"
        ) from exc


def listen_table_changes(conn) -> None:
    try:
        cursor = conn.cursor()
        cursor.execute(f"LISTEN {TABLE_NAME}_changes")
        cursor.close()
        logger.info("postgres LISTEN channel=%s_changes", TABLE_NAME)
    except psycopg2.Error as exc:
        raise SourcePostgresUnavailable(
            f"No se pudo ejecutar LISTEN en {TABLE_NAME}_changes"
        ) from exc
