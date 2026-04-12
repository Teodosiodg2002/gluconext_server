import logging
import select as select_stdlib
from typing import Any

import psycopg2
import psycopg2.extensions

logger = logging.getLogger(__name__)

LISTEN_TIMEOUT = 30
TABLE_NAME = "data_stream_sequence"


def connect_db(db_config: dict[str, Any]):
    try:
        conn = psycopg2.connect(**db_config)
        conn.set_isolation_level(psycopg2.extensions.ISOLATION_LEVEL_READ_COMMITTED)
        logger.info("postgres connected host=%s db=%s", db_config["host"], db_config["database"])
        return conn
    except Exception as e:
        logger.error("postgres connection rejected: %s", e)
        return None


def wait_for_notify(conn, timeout: float = LISTEN_TIMEOUT) -> None:
    logger.debug("listen notify (timeout=%ss)", timeout)
    if select_stdlib.select([conn], [], [], timeout) == ([], [], []):
        logger.debug("notify timeout, checking changes")
    else:
        conn.poll()


def listen_table_changes(conn, table_name: str = TABLE_NAME) -> None:
    cursor = conn.cursor()
    cursor.execute(f"LISTEN {table_name}_changes")
    cursor.close()
    logger.info("postgres LISTEN channel=%s_changes", table_name)
