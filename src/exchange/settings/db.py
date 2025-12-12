from pydantic_settings import BaseSettings, SettingsConfigDict


class DBSettings(BaseSettings):
    """Database connection settings."""

    port: int = 5432
    name: str = "exchange_db"

    model_config = SettingsConfigDict(env_prefix="kafka_db_")


db_settings = DBSettings()
