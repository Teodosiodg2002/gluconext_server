import logging
import threading
from contextlib import asynccontextmanager

from fastapi import FastAPI
from gluconext_common.middleware import attach_logging_middleware

from application.service.recommendation_service import RecommendationService
from infrastructure.adapter.entry.router.recommendation_router import create_router
from infrastructure.adapter.out.persistence.recommendation_sqlalchemy_repository import (
    RecommendationSqlAlchemyRepository,
)
from infrastructure.scheduler.scheduler import run_recommendation_scheduler

logger = logging.getLogger(__name__)


def build_app() -> FastAPI:
    recommendation_repository = RecommendationSqlAlchemyRepository()
    recommendation_service = RecommendationService(recommendation_repository)

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        scheduler_thread = threading.Thread(
            target=run_recommendation_scheduler,
            daemon=True,
            args=(recommendation_service,),
        )
        scheduler_thread.start()
        yield
        logger.info("recommendation resources closed (lifespan shutdown)")

    application = FastAPI(lifespan=lifespan)
    application.include_router(create_router(recommendation_service), prefix="/api")
    attach_logging_middleware(application)

    return application
