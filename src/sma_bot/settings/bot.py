from uuid import uuid4

from pydantic_settings import BaseSettings, SettingsConfigDict


class BotSettings(BaseSettings):
    """Bot SMA algorithm settings."""

    short_period: int = 20
    long_period: int = 50
    buy_price_coef: float = 1.001
    sell_price_coef: float = 0.999
    max_buy_quantity: int = 10
    initial_money: float = 100000
    id: int = int(uuid4())

    model_config = SettingsConfigDict(env_prefix="bot_")


bot_settings = BotSettings()
