from pydantic_settings import BaseSettings, SettingsConfigDict


class TickerSettings(BaseSettings):
    """Ticker info settings."""

    min_name_length: int = 1
    max_name_length: int = 6
    min_emittent_length: int = 3
    max_emittent_length: int = 80

    model_config = SettingsConfigDict(env_prefix="ticker_")


ticker_settings = TickerSettings()
