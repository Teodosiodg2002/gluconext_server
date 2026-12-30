# TFM (US #7, tarea #11): copia de glucose-weight-linear-analytics, sin cambios.
from pydantic_settings import BaseSettings


class DatabaseConfig(BaseSettings):
    db_user: str
    db_password: str
    db_host: str
    db_port: int
    db_name: str

    @property
    def database_url(self) -> str:
        return (
            f"postgresql+psycopg2://{self.db_user}:{self.db_password}"
            f"@{self.db_host}:{self.db_port}/{self.db_name}"
        )
