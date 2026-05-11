import logging
import threading
from contextlib import asynccontextmanager
from datetime import datetime

from fastapi import FastAPI, Request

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

    @application.get("/health")
    def health():
        return {"status": "ok"}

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
