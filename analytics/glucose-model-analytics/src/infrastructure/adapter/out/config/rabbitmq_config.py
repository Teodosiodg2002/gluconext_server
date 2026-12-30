# TFM (US #7, tarea #11): copia de glucose-weight-linear-analytics; solo cambian los nombres.
from pydantic_settings import BaseSettings


class RabbitMQConfig(BaseSettings):
    rabbit_host: str
    rabbit_port: int
    rabbit_user: str
    rabbit_password: str
    exchange_name: str = "gluconext.events"
    queue_name: str = "analytics_glucose_model_queue"
    routing_key_incoming: str = "com.gluconext.glucose_rounded.processed"
    routing_key_outgoing: str = "com.gluconext.prediction_analytics"
