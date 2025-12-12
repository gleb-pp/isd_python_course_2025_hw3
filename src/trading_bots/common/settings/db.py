from pydantic_settings import BaseSettings, SettingsConfigDict


class DBSettings(BaseSettings):
    """Database connection settings."""

    port: int = 5433
    name: str = "bot_db"

    model_config = SettingsConfigDict(env_prefix="bot_db_")


db_settings = DBSettings()
