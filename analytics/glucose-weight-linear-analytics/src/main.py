import logging
import threading

import uvicorn
from fastapi import FastAPI

from application.service.analytics_service import AnalyticsService
from infrastructure.adapter.entry.router.analytics_router import create_router
from infrastructure.adapter.out.http.data_source_http_repository import DataSourceHttpRepository
from infrastructure.adapter.entry.listener.listener import run_processor as run_listener
from infrastructure.adapter.out.persistence.analytics_sqlalchemy_repository import AnalyticsSqlAlchemyRepository
from infrastructure.adapter.out.messaging.analytic_rabbitmq_publisher import AnalyticRabbitMQPublisher

# Servidor web
app = FastAPI()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)

data_source_repository = DataSourceHttpRepository()
analytics_repository = AnalyticsSqlAlchemyRepository()
analytic_publisher = AnalyticRabbitMQPublisher()
analytics_service = AnalyticsService(
    data_source_repository,
    analytics_repository,
    analytic_publisher,
)
router = create_router(analytics_service)
app.include_router(router, prefix="/api")


if __name__ == "__main__":
    # Arranca el listener de RabbitMQ en un hilo
    listener_thread = threading.Thread(target=run_listener, daemon=True, args=(analytics_service,))
    listener_thread.start()
    
    # Arranca el servidor FastAPI en el puerto 6010 (glucose-weight-linear-analytics)
    uvicorn.run("main:app", host="0.0.0.0", port=6010, reload=False)
