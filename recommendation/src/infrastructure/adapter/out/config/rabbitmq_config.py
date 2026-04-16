from pydantic_settings import BaseSettings


class RabbitMQConfig(BaseSettings):
    rabbit_host: str
    rabbit_port: int
    rabbit_user: str
    rabbit_password: str
    exchange_name: str = "gluconext.events"
    queue_name: str = "recommendation_queue"
    routing_key_incoming: str = "com.gluconext.prediction_analytics"
