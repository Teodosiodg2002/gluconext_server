import logging
from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI
import threading
import uvicorn

from infrastructure.adapter.entry.router.glucose_router import create_router
from infrastructure.adapter.entry.listener.listener import run_processor
from infrastructure.adapter.out.persistence.glucose_sqlalchemy_repository import GlucoseSqlAlchemyRepository
from infrastructure.adapter.out.messaging.processed_glucose_rabbitmq_repository import ProcessedGlucoseRabbitMQRepository
from application.service.glucose_service import GlucoseService


# Servidor web
app = FastAPI()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)

glucose_repository = GlucoseSqlAlchemyRepository()
processed_glucose_repository = ProcessedGlucoseRabbitMQRepository()
glucose_service = GlucoseService(glucose_repository, processed_glucose_repository)
router = create_router(glucose_service)
app.include_router(router, prefix="/api")

if __name__ == "__main__":

    # Arranca el listener de RabbitMQ en un hilo
    listener_thread = threading.Thread(target=run_processor, daemon=True, args=(glucose_service,))
    listener_thread.start()
    
    # Arranca el servidor FastAPI en el puerto 6010
    uvicorn.run("main:app", host="0.0.0.0", port=6010, reload=False)
