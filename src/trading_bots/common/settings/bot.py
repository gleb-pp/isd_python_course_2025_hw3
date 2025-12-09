from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class BotMainSettings(BaseSettings):
    """Bot settings."""

    algorithm: Literal["SMA", "Mean Reversion", "Momentum"] = "SMA"
    initial_money: float = 100000
    portfolio_statistics_interval: int = 10
    buy_price_coef: float = 1.001
    sell_price_coef: float = 0.999
    max_buy_quantity: int = 10

    model_config = SettingsConfigDict(env_prefix="bot_")


bot_main_settings = BotMainSettings()
