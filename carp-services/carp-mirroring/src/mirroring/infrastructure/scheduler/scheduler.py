import logging
import time

from mirroring.application.use_cases import ExecuteMirrorDataUseCase
from mirroring.domain.exceptions import (
    MessagingUnavailable,
    MirroringStoreUnavailable,
    MirrorInfrastructureError,
    SourcePostgresUnavailable,
)
from mirroring.infrastructure.out.adapters import (
    PostgresDataSequenceRepository,
    PostgresMirroringRepository,
    RabbitMeasurementEventPublisher,
)
from mirroring.infrastructure.out.config.carp_database_settings import CarpDatabaseSettings
from mirroring.infrastructure.out.config.mirroring_database_settings import (
    MirroringDatabaseSettings,
)
from mirroring.infrastructure.out.config.rabbitmq_settings import RabbitMQSettings
from mirroring.infrastructure.out.entity.mirrored_data_sequence_entity import (
    Base as MirroringBase,
)
from mirroring.infrastructure.out.rabbit_channel_provider import RabbitChannelProvider
import mirroring.infrastructure.scheduler.postgres_notify as pg
from sqlalchemy import create_engine

logger = logging.getLogger(__name__)

SLEEP_TIME = 5


def run_mirroring() -> None:
    database_settings = CarpDatabaseSettings()
    mirroring_settings = MirroringDatabaseSettings()
    rabbit_settings = RabbitMQSettings()

    carp_engine = create_engine(database_settings.database_url, pool_pre_ping=True)
    mirroring_engine = create_engine(mirroring_settings.mirroring_db_url, pool_pre_ping=True)
    MirroringBase.metadata.create_all(mirroring_engine)

    mirroring_repository = PostgresMirroringRepository(mirroring_engine)
    data_sequence_repository = PostgresDataSequenceRepository(carp_engine)

    rabbit_channel_provider = RabbitChannelProvider(rabbit_settings)
    event_publisher = RabbitMeasurementEventPublisher(
        rabbit_channel_provider, rabbit_settings
    )
    execute_mirror_data_use_case = ExecuteMirrorDataUseCase(
        event_publisher,
        mirroring_repository,
        data_sequence_repository,
    )

    logger.info("Starting mirroring scheduler for table %s", "data_stream_sequence")

    conn = None

    try:
        while True:
            try:
                if not conn or conn.closed:
                    conn = pg.connect_db(database_settings)
                    if conn:
                        pg.listen_table_changes(conn)

                if not conn:
                    time.sleep(SLEEP_TIME)
                    continue

                pg.wait_for_notify(conn)
                execute_mirror_data_use_case.execute()

            except SourcePostgresUnavailable as exc:
                logger.error("postgres CARP (LISTEN / fuente): %s", exc)
                if conn:
                    try:
                        conn.close()
                    except Exception:
                        pass
                conn = None
                time.sleep(SLEEP_TIME)
            except MirroringStoreUnavailable as exc:
                logger.error("almacén SQLAlchemy (mirroring o lectura CARP): %s", exc)
                time.sleep(SLEEP_TIME)
            except MessagingUnavailable as exc:
                logger.warning("mensajería RabbitMQ: %s", exc)
                time.sleep(SLEEP_TIME)
            except MirrorInfrastructureError as exc:
                logger.warning("infraestructura (reintento): %s", exc)
                time.sleep(SLEEP_TIME)
            except Exception:
                logger.exception(
                    "error inesperado en el bucle (posible bug); no se enmascara"
                )
                raise
    finally:
        rabbit_channel_provider.close()
