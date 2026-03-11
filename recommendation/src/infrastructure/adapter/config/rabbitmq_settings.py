from pydantic_settings import BaseSettings


class RabbitMQSettings(BaseSettings):
    rabbit_host: str
    rabbit_user: str
    rabbit_password: str
    exchange_name: str = "generated_analytic_updates"
    queue_name: str = "recommendation_queue"
    routing_key: str = "analytic_generated"
