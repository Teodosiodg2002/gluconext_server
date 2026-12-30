# TFM (US #7, tarea #11): copia de glucose-weight-linear-analytics, sin cambios.
from pydantic_settings import BaseSettings

class HttpApiConfig(BaseSettings):
    data_api_composer_host: str
    data_api_composer_port: int
    api_timeout_seconds: float = 10.0
    api_batch_timeout_seconds: float = 60.0
    data_queries_batch_max_size: int = 25

    @property
    def api_base_url(self) -> str:
        return f"http://{self.data_api_composer_host}:{self.data_api_composer_port}"
