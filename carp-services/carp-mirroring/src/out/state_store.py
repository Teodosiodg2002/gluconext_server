import logging
import os
from typing import Any

import psycopg2
import psycopg2.extensions
import psycopg2.extras

from config.state_database_settings import StateDatabaseSettings
from mirroring.constants import LISTEN_TIMEOUT

logger = logging.getLogger(__name__)

LEGACY_STATE_FILE = "/app/state_data/mirroring_state.txt"


def _state_config_from_settings(settings: StateDatabaseSettings) -> dict[str, Any]:
    return {
        "host": settings.state_db_host,
        "port": settings.state_db_port,
        "database": settings.state_db_name,
        "user": settings.state_db_user,
        "password": settings.state_db_password,
        "connect_timeout": LISTEN_TIMEOUT,
    }


def connect_state_db(settings: StateDatabaseSettings):
    cfg = _state_config_from_settings(settings)
    try:
        conn = psycopg2.connect(**cfg)
        conn.set_isolation_level(psycopg2.extensions.ISOLATION_LEVEL_READ_COMMITTED)
        logger.info(
            "mirroring state db connected host=%s db=%s",
            cfg["host"],
            cfg["database"],
        )
        return conn
    except Exception as e:
        logger.error("mirroring state db connection rejected: %s", e)
        return None


def get_last_sequence_id(conn) -> int:
    with conn.cursor() as cur:
        cur.execute(
            "SELECT last_sequence_id FROM mirroring_checkpoint WHERE id = 1",
        )
        row = cur.fetchone()
    if row is None:
        return 0
    last = int(row[0])
    logger.debug("checkpoint last_sequence_id=%s", last)
    return last


def save_batch(conn, rows: list, max_sequence_id: int) -> None:
    if not rows:
        return
    try:
        with conn.cursor() as cur:
            for row in rows:
                snap = row["snapshot"]
                if isinstance(snap, str):
                    payload = snap
                else:
                    payload = psycopg2.extras.Json(snap)
                uid = row.get("user_id")
                cur.execute(
                    """
                    INSERT INTO mirroring_read (sequence_id, user_id, study_id, snapshot, received_by_carp_at)
                    VALUES (%s, %s, %s, %s, %s)
                    ON CONFLICT (sequence_id) DO UPDATE SET
                      user_id = EXCLUDED.user_id,
                      study_id = EXCLUDED.study_id,
                      snapshot = EXCLUDED.snapshot,
                      received_by_carp_at = EXCLUDED.received_by_carp_at,
                      updated_at = now()
                    """,
                    (
                        row["sequence_id"],
                        None if uid is None else str(uid),
                        row.get("study_id"),
                        payload,
                        row.get("received_by_carp_at"),
                    ),
                )
            cur.execute(
                """
                INSERT INTO mirroring_checkpoint (id, last_sequence_id)
                VALUES (1, %s)
                ON CONFLICT (id) DO UPDATE SET
                    last_sequence_id = EXCLUDED.last_sequence_id,
                    updated_at = now()
                """,
                (max_sequence_id,),
            )
        conn.commit()
        logger.debug(
            "state db guardado reads=%s max_sequence_id=%s",
            len(rows),
            max_sequence_id,
        )
    except Exception:
        conn.rollback()
        raise
