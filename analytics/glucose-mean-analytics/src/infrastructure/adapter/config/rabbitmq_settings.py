from pydantic_settings import BaseSettings

class RabbitMQSettings(BaseSettings):   
    rabbit_host: str
    rabbit_user: str
    rabbit_password: str
    exchange_name: str = "gluconext.events"
    queue_name: str = "analytics_glucose_mean_queue"
    routing_key_incoming: str = "processed_glucose_rounded"
    routing_key_outgoing: str = "analytic"