import logging
import time
from typing import Any

import psycopg2
from sqlalchemy import create_engine

from mirroring.infrastructure.out.config.carp_database_settings import CarpDatabaseSettings
from mirroring.infrastructure.out.config.rabbitmq_settings import RabbitMQSettings
from mirroring.infrastructure.out.config.mirroring_database_settings import MirroringDatabaseSettings

import mirroring.infrastructure.scheduler.config.postgres as pg
import mirroring.infrastructure.scheduler.config.rabbit as rb

from mirroring.application.use_cases import ExecuteMirrorDataUseCase
from mirroring.infrastructure.out.adapters import (
    PostgresDataSequenceRepository,
    PostgresMirroringRepository,
    RabbitMeasurementEventPublisher,
)
from mirroring.infrastructure.out.entity.mirrored_data_sequence_entity import (
    Base as MirroringBase,
)

logger = logging.getLogger(__name__)

SLEEP_TIME = 5


def _db_config_from_settings(settings: CarpDatabaseSettings) -> dict[str, Any]:
    return {
        "host": settings.db_host,
        "port": settings.db_port,
        "database": settings.db_name,
        "user": settings.db_user,
        "password": settings.db_password,
        "connect_timeout": 20,
    }


def run_mirroring() -> None:
    database_settings = CarpDatabaseSettings()
    mirroring_settings = MirroringDatabaseSettings()
    rabbit_settings = RabbitMQSettings()
    db_config = _db_config_from_settings(database_settings)

    carp_engine = create_engine(database_settings.database_url, pool_pre_ping=True)
    mirroring_engine = create_engine(mirroring_settings.mirroring_db_url, pool_pre_ping=True)
    MirroringBase.metadata.create_all(mirroring_engine)

    mirroring_repository = PostgresMirroringRepository(mirroring_engine)
    data_sequence_repository = PostgresDataSequenceRepository(carp_engine)

    logger.info("Starting mirroring microservice for table %s", "data_stream_sequence")
    logger.info(
        "Target dependencies: carp_postgres=%s mirroring_postgres=%s rabbitmq=%s",
        db_config["host"],
        mirroring_settings.mirroring_db_host,
        rabbit_settings.rabbit_host,
    )

    conn = None
    rabbit_connection = None
    rabbit_channel = None

    try:
        while True:
            try:
                if not conn or conn.closed:
                    conn = pg.connect_db(db_config)
                    if conn:
                        pg.listen_table_changes(conn, "data_stream_sequence")

                if not rabbit_connection or not rabbit_connection.is_open:
                    if rabbit_connection:
                        try:
                            rabbit_connection.close()
                        except Exception:
                            pass
                    rabbit_connection, rabbit_channel = rb.connect(rabbit_settings)

                if not conn or not rabbit_channel:
                    time.sleep(SLEEP_TIME)
                    continue

                pg.wait_for_notify(conn, timeout=20)

                logger.info("executing use case")
                event_publisher = RabbitMeasurementEventPublisher(rabbit_channel, rabbit_settings)
                execute_mirror_data_use_case = ExecuteMirrorDataUseCase(
                    event_publisher,
                    mirroring_repository,
                    data_sequence_repository,
                )
                execute_mirror_data_use_case.execute()

            except psycopg2.OperationalError as e:
                logger.error("postgres operational error: %s", e)
                if conn:
                    try:
                        conn.close()
                    except Exception:
                        pass
                conn = None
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
