import logging
import threading
from contextlib import asynccontextmanager

from fastapi import FastAPI
from gluconext_common.middleware import attach_logging_middleware

from application.service.glucose_service import GlucoseService
from infrastructure.adapter.entry.router.glucose_router import create_router
from infrastructure.adapter.out.config.rabbitmq_config import RabbitMQConfig
from infrastructure.adapter.out.persistence.glucose_sqlalchemy_repository import (
    GlucoseSqlAlchemyRepository,
)
from infrastructure.adapter.out.rabbit.rabbit_channel_provider import RabbitChannelProvider
from infrastructure.adapter.out.service.rabbit_processed_glucose_event_publisher_service import (
    RabbitProcessedGlucoseEventPublisherService,
)
from infrastructure.adapter.entry.scheduler.scheduler import run_glucose_scheduler

logger = logging.getLogger(__name__)


def build_app() -> FastAPI:
    rabbit_config = RabbitMQConfig()
    
    rabbit_channel_provider = RabbitChannelProvider(rabbit_config)
    sqlalchemy_repository = GlucoseSqlAlchemyRepository()

    processed_glucose_publisher = RabbitProcessedGlucoseEventPublisherService(
        rabbit_channel_provider, rabbit_config
    )
    
    service = GlucoseService(sqlalchemy_repository, processed_glucose_publisher)

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        scheduler_thread = threading.Thread(
            target=run_glucose_scheduler,
            daemon=True,
            args=(service,),
        )
        scheduler_thread.start()
        yield
        rabbit_channel_provider.close()
        logger.info("rabbitmq publisher provider closed (lifespan shutdown)")

    application = FastAPI(lifespan=lifespan)
    application.include_router(create_router(service), prefix="/api")
    attach_logging_middleware(application)

    return application
