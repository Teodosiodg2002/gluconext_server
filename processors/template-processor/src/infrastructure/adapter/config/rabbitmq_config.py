from pydantic_settings import BaseSettings


class RabbitMQSettings(BaseSettings):
    rabbit_host: str
    rabbit_user: str
    rabbit_password: str
    incoming_exchange: str = "glucose_updates"
    queue_name: str = "template_metric_processing_queue"
    routing_key_incoming: str = "carp_template_metric"
