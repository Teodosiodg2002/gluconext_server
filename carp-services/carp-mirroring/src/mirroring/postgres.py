import logging
from select import select
from typing import Any

import psycopg2
import psycopg2.extras
import psycopg2.extensions

from mirroring.constants import BATCH_SIZE, ID_COLUMN, LISTEN_TIMEOUT, TABLE_NAME

logger = logging.getLogger(__name__)


def connect_db(db_config: dict[str, Any]):
    try:
        conn = psycopg2.connect(**db_config)
        conn.set_isolation_level(psycopg2.extensions.ISOLATION_LEVEL_READ_COMMITTED)
        logger.info("postgres connected host=%s db=%s", db_config["host"], db_config["database"])
        return conn
    except Exception as e:
        logger.error("postgres connection rejected: %s", e)
        return None


def fetch_batch(conn, last_id: int) -> list:
    try:
        cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        query = f"""
            SELECT dsq.id AS sequence_id,
            dsq.created_by AS user_id,
            pg.snapshot->'participations'->0->'invitation'->'applicationData'->>'studyId' AS study_id,
            dsq.snapshot AS snapshot,
            dsq.created_at AS received_by_carp_at
            FROM data_stream_sequence dsq
            JOIN data_stream_ids dsi ON dsq.data_stream_id = dsi.id
            JOIN participant_groups pg ON pg.snapshot->>'studyDeploymentId' = dsi.study_deployment_id
            WHERE {ID_COLUMN} > %s
            ORDER BY {ID_COLUMN} ASC
            LIMIT %s
        """
        cursor.execute(query, (last_id, BATCH_SIZE))
        rows = cursor.fetchall()
        cursor.close()
        return rows
    except Exception as e:
        logger.error("batch query failed: %s", e)
        return []


def wait_for_notify(conn, timeout: float = LISTEN_TIMEOUT) -> None:
    logger.debug("listen notify (timeout=%ss)", timeout)
    if select([conn], [], [], timeout) == ([], [], []):
        logger.debug("notify timeout, checking changes")
    else:
        conn.poll()


def listen_table_changes(conn, table_name: str = TABLE_NAME) -> None:
    cursor = conn.cursor()
    cursor.execute(f"LISTEN {table_name}_changes")
    cursor.close()
    logger.info("postgres LISTEN channel=%s_changes", table_name)
