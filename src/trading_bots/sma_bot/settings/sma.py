from pydantic_settings import BaseSettings, SettingsConfigDict


class SMASettings(BaseSettings):
    """Bot SMA algorithm settings."""

    short_period: int = 20
    long_period: int = 50
    buy_price_coef: float = 1.001
    sell_price_coef: float = 0.999
    max_buy_quantity: int = 10
    initial_money: float = 100000
    portfolio_statistics_interval: int = 10

    model_config = SettingsConfigDict(env_prefix="bot_")


sma_settings = SMASettings()
