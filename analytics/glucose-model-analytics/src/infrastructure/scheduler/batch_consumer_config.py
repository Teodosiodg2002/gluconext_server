# TFM (US #7, tarea #11): copia de glucose-weight-linear-analytics, sin cambios.
from pydantic_settings import BaseSettings


class BatchConsumerConfig(BaseSettings):
    batch_size: int = 500
    flush_interval_seconds: float = 2.0
    prefetch_count: int = 500
