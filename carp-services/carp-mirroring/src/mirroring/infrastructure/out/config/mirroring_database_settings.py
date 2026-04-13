from pydantic_settings import BaseSettings, SettingsConfigDict


class MirroringDatabaseSettings(BaseSettings):
    """Conexión a la PostgreSQL de mirroring"""

    model_config = SettingsConfigDict(extra="ignore")

    mirroring_db_host: str
    mirroring_db_port: int = 5432
    mirroring_db_name: str = "mirroring"
    mirroring_db_user: str
    mirroring_db_password: str

    @property
    def mirroring_db_url(self) -> str:
        return (
            f"postgresql+psycopg2://{self.mirroring_db_user}:{self.mirroring_db_password}"
            f"@{self.mirroring_db_host}:{self.mirroring_db_port}/{self.mirroring_db_name}"
        )
