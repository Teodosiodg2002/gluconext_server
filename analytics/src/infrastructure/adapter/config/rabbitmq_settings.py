from pydantic_settings import BaseSettings

class RabbitMQSettings(BaseSettings):   
    rabbit_host: str
    rabbit_user: str
    rabbit_password: str
    exchange_processed_glucose_name: str = "processed_glucose_updates"
    exchange_generated_analytic_name: str = "generated_analytic_updates"
    routing_key_generated_analytic: str = "analytic_generated"
    queue_name: str = "analytics_queue"
