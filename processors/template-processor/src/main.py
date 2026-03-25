import logging
import threading

import uvicorn
from dotenv import load_dotenv
from fastapi import FastAPI

load_dotenv()

from application.service.template_metric_service import TemplateMetricService
from infrastructure.adapter.entry.listener.listener import run_processor
from infrastructure.adapter.entry.router.template_metric_router import create_router
from infrastructure.adapter.out.persistence.template_metric_sqlalchemy_repository import (
    TemplateMetricSqlAlchemyRepository,
)

app = FastAPI()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)

sqlalchemy_repository = TemplateMetricSqlAlchemyRepository()
service = TemplateMetricService(sqlalchemy_repository)
router = create_router(service)
app.include_router(router, prefix="/api")

if __name__ == "__main__":
    listener_thread = threading.Thread(
        target=run_processor, daemon=True, args=(service,)
    )
    listener_thread.start()

    uvicorn.run("main:app", host="0.0.0.0", port=6090, reload=False)
