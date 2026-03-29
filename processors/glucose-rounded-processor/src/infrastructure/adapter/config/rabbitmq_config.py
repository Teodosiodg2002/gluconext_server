from pydantic_settings import BaseSettings

class RabbitMQSettings(BaseSettings):   
    rabbit_host: str
    rabbit_user: str
    rabbit_password: str
    exchange_name: str = "gluconext.events"
    queue_name: str = "glucose_rounded_processing_queue"
    routing_key_incoming: str = "measurement.glucose"
    routing_key_outgoing: str = "processed_glucose_rounded"