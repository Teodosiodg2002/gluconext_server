# TFM (US #7, tarea #11): dónde está el selector.
from pydantic_settings import BaseSettings


class ModelSelectorConfig(BaseSettings):
    model_selector_host: str
    model_selector_port: int
    model_selector_timeout_seconds: float = 10.0

    @property
    def base_url(self) -> str:
        return f"http://{self.model_selector_host}:{self.model_selector_port}"
