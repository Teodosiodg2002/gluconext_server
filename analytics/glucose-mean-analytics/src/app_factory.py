import logging
import threading
from contextlib import asynccontextmanager
from datetime import datetime

from fastapi import FastAPI, Request

from application.service.analytics_service import AnalyticsService
from infrastructure.adapter.entry.router.analytics_router import create_router
from infrastructure.adapter.out.config.rabbitmq_config import RabbitMQConfig
from infrastructure.adapter.out.http.data_source_http_repository import DataSourceHttpRepository
from infrastructure.adapter.out.persistence.analytics_sqlalchemy_repository import (
    AnalyticsSqlAlchemyRepository,
)
from infrastructure.adapter.out.rabbit.rabbit_channel_provider import RabbitChannelProvider
from infrastructure.adapter.out.services.rabbit_analytic_event_publisher_service import (
    RabbitAnalyticEventPublisherService,
)
from infrastructure.scheduler.scheduler import run_analytics_scheduler

logger = logging.getLogger(__name__)


def build_app() -> FastAPI:
    rabbit_config = RabbitMQConfig()

    rabbit_channel_provider = RabbitChannelProvider(rabbit_config)
    data_source_repository = DataSourceHttpRepository()
    analytics_repository = AnalyticsSqlAlchemyRepository()
    analytic_event_publisher = RabbitAnalyticEventPublisherService(
        rabbit_channel_provider,
        rabbit_config,
    )
    service = AnalyticsService(
        data_source_repository,
        analytics_repository,
        analytic_event_publisher,
    )

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        scheduler_thread = threading.Thread(
            target=run_analytics_scheduler,
            daemon=True,
            args=(service,),
        )
        scheduler_thread.start()
        yield
        data_source_repository.close()
        rabbit_channel_provider.close()
        logger.info("analytics resources closed (lifespan shutdown)")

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
