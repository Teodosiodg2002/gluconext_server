import logging
from datetime import datetime

from fastapi import FastAPI, Request

logger = logging.getLogger(__name__)


def attach_logging_middleware(app: FastAPI) -> None:
    @app.middleware("http")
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
