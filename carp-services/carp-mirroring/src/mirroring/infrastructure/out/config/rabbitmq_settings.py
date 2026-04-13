from pydantic_settings import BaseSettings

class RabbitMQSettings(BaseSettings):   
    rabbit_host: str
    rabbit_port: int
    rabbit_user: str
    rabbit_password: str
    exchange_name: str = "gluconext.events"
