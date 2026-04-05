from pydantic_settings import BaseSettings

class RabbitMQSettings(BaseSettings):   
    rabbit_host: str
    rabbit_user: str
    rabbit_password: str
    exchange_name: str = "gluconext.events"
    routing_key_glucose: str = "measurement.glucose"
    routing_key_step: str = "measurement.step"
