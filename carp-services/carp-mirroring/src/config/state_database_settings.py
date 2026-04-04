from pydantic_settings import BaseSettings, SettingsConfigDict


class StateDatabaseSettings(BaseSettings):
    """Conexión a la PostgreSQL de estado del mirroring (fuera de CARP)."""

    model_config = SettingsConfigDict(extra="ignore")

    state_db_host: str
    state_db_port: int = 5432
    state_db_name: str = "mirroring_state"
    state_db_user: str
    state_db_password: str
