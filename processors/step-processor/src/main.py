import logging
import threading

import uvicorn
from dotenv import load_dotenv
from fastapi import FastAPI

load_dotenv()

from application.service.step_service import StepService
from infrastructure.adapter.entry.listener.listener import run_processor
from infrastructure.adapter.entry.router.step_router import create_router
from infrastructure.adapter.out.persistence.step_sqlalchemy_repository import (
    StepSqlAlchemyRepository,
)

app = FastAPI()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)

sqlalchemy_repository = StepSqlAlchemyRepository()
service = StepService(sqlalchemy_repository)
router = create_router(service)
app.include_router(router, prefix="/api")

if __name__ == "__main__":
    listener_thread = threading.Thread(
        target=run_processor, daemon=True, args=(service,)
    )
    listener_thread.start()

    # Puerto distinto de glucose-processor (6010) para convivir en local
    uvicorn.run("main:app", host="0.0.0.0", port=6020, reload=False)
