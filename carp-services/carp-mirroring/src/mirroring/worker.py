import logging
import time
from typing import Any

import psycopg2

from config.database_settings import DatabaseSettings
from config.rabbitmq_settings import RabbitMQSettings
from config.state_database_settings import StateDatabaseSettings
from mirroring import events as event_handlers
from mirroring.constants import LISTEN_TIMEOUT, SLEEP_TIME, TABLE_NAME
from mirroring import postgres as pg
from mirroring import rabbit as mq
from out import state_store

logger = logging.getLogger(__name__)


def _db_config_from_settings(settings: DatabaseSettings) -> dict[str, Any]:
    return {
        "host": settings.db_host,
        "port": settings.db_port,
        "database": settings.db_name,
        "user": settings.db_user,
        "password": settings.db_password,
        "connect_timeout": LISTEN_TIMEOUT,
    }


def run_mirroring() -> None:
    database_settings = DatabaseSettings()
    state_database_settings = StateDatabaseSettings()
    rabbit_settings = RabbitMQSettings()
    db_config = _db_config_from_settings(database_settings)

    logger.info("Starting mirroring microservice for table %s", TABLE_NAME)
    logger.info(
        "Target dependencies: carp_postgres=%s state_postgres=%s rabbitmq=%s",
        db_config["host"],
        state_database_settings.state_db_host,
        rabbit_settings.rabbit_host,
    )

    conn = None
    state_conn = None
    rabbit_connection = None
    rabbit_channel = None

    try:
        while True:
            try:
                if not conn or conn.closed:
                    conn = pg.connect_db(db_config)
                    if conn:
                        pg.listen_table_changes(conn, TABLE_NAME)

                if not state_conn or state_conn.closed:
                    state_conn = state_store.connect_state_db(state_database_settings)

                if not rabbit_connection or not rabbit_connection.is_open:
                    if rabbit_connection:
                        try:
                            rabbit_connection.close()
                        except Exception:
                            pass
                    rabbit_connection, rabbit_channel = mq.connect(rabbit_settings)

                if not conn or not state_conn or not rabbit_channel:
                    time.sleep(SLEEP_TIME)
                    continue

                pg.wait_for_notify(conn, timeout=LISTEN_TIMEOUT)

                last_id = state_store.get_last_sequence_id(state_conn)
                rows = pg.fetch_batch(conn, last_id)
                if not rows:
                    continue

                logger.debug("batch rows=%s from sequence id=%s", len(rows), last_id)

                extracted = event_handlers.extract_glucose_events(rows)
                event_handlers.publish_events(extracted, rabbit_channel, rabbit_settings)

                max_id_in_batch = rows[-1]["sequence_id"] if rows else last_id
                state_store.save_batch(state_conn, rows, max_id_in_batch)

                logger.debug(
                    "batch published events=%s max_sequence_id=%s",
                    len(extracted),
                    max_id_in_batch,
                )

            except psycopg2.OperationalError as e:
                logger.error("postgres operational error: %s", e)
                if conn:
                    try:
                        conn.close()
                    except Exception:
                        pass
                conn = None
                if state_conn:
                    try:
                        state_conn.close()
                    except Exception:
                        pass
                state_conn = None
                time.sleep(SLEEP_TIME)
            except Exception as e:
                logger.error("main loop: %s", e, exc_info=True)
                time.sleep(SLEEP_TIME)
    finally:
        if rabbit_connection and rabbit_connection.is_open:
            try:
                rabbit_connection.close()
                logger.info("rabbitmq connection closed")
            except Exception:
                pass
