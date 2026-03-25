from pydantic_settings import BaseSettings


class RabbitMQSettings(BaseSettings):
    rabbit_host: str
    rabbit_user: str
    rabbit_password: str
    exchange_name: str = "gluconext.events"
    exchange_processed_glucose_name: str = "processed_glucose_updates"
    queue_name: str = "glucose_processing_queue"
    routing_key_incoming: str = "measurement.glucose"