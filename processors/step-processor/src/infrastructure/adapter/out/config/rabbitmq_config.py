from pydantic_settings import BaseSettings


class RabbitMQConfig(BaseSettings):
    rabbit_host: str
    rabbit_port: int
    rabbit_user: str
    rabbit_password: str
    exchange_name: str = "gluconext.events"
    queue_name: str = "step_processing_queue"
    routing_key_incoming: str = "dk.cachet.carp.stepcount"
    routing_key_outgoing: str = "com.gluconext.step.processed"
