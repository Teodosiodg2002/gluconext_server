from pydantic_settings import BaseSettings


class RabbitMQSettings(BaseSettings):
    rabbit_host: str
    rabbit_user: str
    rabbit_password: str
    exchange_name: str = "gluconext.events"
    queue_name: str = "template_metric_processing_queue"
    routing_key_incoming: str = "template_metric_updated"
