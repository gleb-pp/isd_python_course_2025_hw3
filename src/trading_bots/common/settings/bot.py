from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class BotModeSettings(BaseSettings):
    """Bot settings."""

    algorithm: Literal["SMA", "Mean Reversion", "Momentum"] = "SMA"

    model_config = SettingsConfigDict(env_prefix="bot_")


bot_mode_settings = BotModeSettings()
