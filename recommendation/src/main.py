import logging
import threading

import uvicorn
from fastapi import FastAPI

from application.service.recommendation_service import RecommendationService
from infrastructure.adapter.entry.listener.listener import run_processor as run_listener
from infrastructure.adapter.entry.router.recommendation_router import create_router
from infrastructure.adapter.out.persistence.recommendation_sqlalchemy_repository import (
    RecommendationSqlAlchemyRepository,
)

app = FastAPI()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)

recommendation_repository = RecommendationSqlAlchemyRepository()
recommendation_service = RecommendationService(recommendation_repository)
router = create_router(recommendation_service)
app.include_router(router, prefix="/api")


@app.get("/health")
def health():
    return {"status": "ok"}


if __name__ == "__main__":
    listener_thread = threading.Thread(
        target=run_listener,
        daemon=True,
        args=(recommendation_service,),
    )
    listener_thread.start()

    uvicorn.run("main:app", host="0.0.0.0", port=6011, reload=False)
