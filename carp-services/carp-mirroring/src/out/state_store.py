import logging
import os
from typing import Any

import psycopg2
import psycopg2.extensions
import psycopg2.extras

from config.state_database_settings import StateDatabaseSettings
from mirroring.constants import CHECKPOINT_SOURCE, LISTEN_TIMEOUT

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
    """Último sequence_id procesado; si no hay fila, intenta migrar desde mirroring_state.txt."""
    with conn.cursor() as cur:
        cur.execute(
            "SELECT last_sequence_id FROM mirroring_checkpoint WHERE source = %s",
            (CHECKPOINT_SOURCE,),
        )
        row = cur.fetchone()
    if row is not None:
        last = int(row[0])
        logger.debug("checkpoint source=%s last_sequence_id=%s", CHECKPOINT_SOURCE, last)
        return last

    if os.path.exists(LEGACY_STATE_FILE):
        try:
            with open(LEGACY_STATE_FILE, encoding="utf-8") as f:
                last = int(f.read().strip())
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO mirroring_checkpoint (source, last_sequence_id)
                    VALUES (%s, %s)
                    ON CONFLICT (source) DO UPDATE SET
                      last_sequence_id = EXCLUDED.last_sequence_id,
                      updated_at = now()
                    """,
                    (CHECKPOINT_SOURCE, last),
                )
            conn.commit()
            logger.info(
                "checkpoint migrado desde %s last_sequence_id=%s",
                LEGACY_STATE_FILE,
                last,
            )
            return last
        except Exception as e:
            conn.rollback()
            logger.warning("migración checkpoint desde fichero fallida: %s", e)

    return 0


def save_batch(conn, rows: list, max_sequence_id: int) -> None:
    """Inserta/actualiza lecturas y avanza el checkpoint en una sola transacción."""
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
                    INSERT INTO mirroring_read (sequence_id, user_id, study_id, snapshot)
                    VALUES (%s, %s, %s, %s)
                    ON CONFLICT (sequence_id) DO UPDATE SET
                      user_id = EXCLUDED.user_id,
                      study_id = EXCLUDED.study_id,
                      snapshot = EXCLUDED.snapshot,
                      read_at = now()
                    """,
                    (
                        row["sequence_id"],
                        None if uid is None else str(uid),
                        row.get("study_id"),
                        payload,
                    ),
                )
            cur.execute(
                """
                INSERT INTO mirroring_checkpoint (source, last_sequence_id)
                VALUES (%s, %s)
                ON CONFLICT (source) DO UPDATE SET
                  last_sequence_id = EXCLUDED.last_sequence_id,
                  updated_at = now()
                """,
                (CHECKPOINT_SOURCE, max_sequence_id),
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
