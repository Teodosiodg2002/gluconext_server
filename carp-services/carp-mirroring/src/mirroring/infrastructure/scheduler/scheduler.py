import logging
import time
from sqlalchemy import create_engine

from mirroring.application.use_cases import ExecuteMirrorDataUseCase
from mirroring.domain.exceptions import (
    MessagingUnavailable,
    MirroringStoreUnavailable,
    MirrorInfrastructureError,
    SourcePostgresUnavailable,
)
from mirroring.infrastructure.adapter.out.repository import (
    PostgresDataSequenceRepository,
    PostgresMirroringRepository,
)
from mirroring.infrastructure.adapter.out.services.rabbit_measurement_event_publish_service import (
    RabbitMeasurementEventPublishService,
)

from mirroring.infrastructure.adapter.out.config.carp_database_config import CarpDatabaseConfig
from mirroring.infrastructure.adapter.out.config.mirroring_database_config import MirroringDatabaseConfig
from mirroring.infrastructure.adapter.out.config.rabbitmq_config import RabbitMQConfig
from mirroring.infrastructure.adapter.out.rabbitmq.rabbit_channel_provider import RabbitChannelProvider
import mirroring.infrastructure.scheduler.postgres_notify as pg

logger = logging.getLogger(__name__)

SLEEP_TIME = 5

def run_mirroring() -> None:
    database_config = CarpDatabaseConfig()
    mirroring_config = MirroringDatabaseConfig()
    rabbit_config = RabbitMQConfig()

    carp_engine = create_engine(database_config.database_url, pool_pre_ping=True)
    mirroring_engine = create_engine(mirroring_config.mirroring_db_url, pool_pre_ping=True)

    mirroring_repository = PostgresMirroringRepository(mirroring_engine)
    data_sequence_repository = PostgresDataSequenceRepository(carp_engine)

    rabbit_channel_provider = RabbitChannelProvider(rabbit_config)
    event_publisher = RabbitMeasurementEventPublishService(
        rabbit_channel_provider, rabbit_config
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
                conn = pg.ensure_listen_connection(database_config, conn)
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
        carp_engine.dispose()
        mirroring_engine.dispose()