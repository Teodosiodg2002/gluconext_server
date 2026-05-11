import logging
import threading
from contextlib import asynccontextmanager
from datetime import datetime

from fastapi import FastAPI, Request

from application.service.step_service import StepService
from infrastructure.adapter.entry.router.step_router import create_router
from infrastructure.adapter.out.persistence.step_sqlalchemy_repository import (
    StepSqlAlchemyRepository,
)
from infrastructure.scheduler.scheduler import run_step_scheduler
from infrastructure.adapter.out.config.rabbitmq_config import RabbitMQConfig
from infrastructure.adapter.out.rabbit.rabbit_channel_provider import RabbitChannelProvider
from infrastructure.adapter.out.service.rabbit_processed_step_event_publisher_service import RabbitProcessedStepEventPublisherService

logger = logging.getLogger(__name__)


def build_app() -> FastAPI:
    rabbit_config = RabbitMQConfig()
    rabbit_channel_provider = RabbitChannelProvider(rabbit_config)
    sqlalchemy_repository = StepSqlAlchemyRepository()
    event_publisher = RabbitProcessedStepEventPublisherService(rabbit_channel_provider, rabbit_config)
    service = StepService(sqlalchemy_repository, event_publisher)

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        scheduler_thread = threading.Thread(
            target=run_step_scheduler,
            daemon=True,
            args=(service,),
        )
        scheduler_thread.start()
        yield

    application = FastAPI(lifespan=lifespan)
    application.include_router(create_router(service), prefix="/api")

    @application.middleware("http")
    async def log_requests(request: Request, call_next):
        response = await call_next(request)
        logger.info(
            "%s | %s %s | %d",
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            request.method,
            request.url.path,
            response.status_code,
        )
        return response

    return application
