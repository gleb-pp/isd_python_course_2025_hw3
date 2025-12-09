from trading_bots.common.settings.bot import BotMainSettings


class SMASettings(BotMainSettings):
    """Bot SMA algorithm settings."""

    short_period: int = 20
    long_period: int = 50


sma_settings = SMASettings()
