from pydantic_settings import BaseSettings
import os

class HttpApiSettings(BaseSettings):
    """Configuración para conectar con la API HTTP de origen de datos."""

    api_base_url: str = f"http://{os.getenv('DATA_SOURCE_API_HOST')}:{os.getenv('DATA_SOURCE_API_PORT')}"
    api_timeout_seconds: float = 10.0