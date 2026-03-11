from pydantic_settings import BaseSettings

class RabbitMQSettings(BaseSettings):   
    rabbit_host: str
    rabbit_user: str
    rabbit_password: str
    exchange_glucose_name: str = "glucose_updates"
    exchange_processed_glucose_name: str = "processed_glucose_updates"
    queue_name: str = "glucose_rounded_processing_queue"
