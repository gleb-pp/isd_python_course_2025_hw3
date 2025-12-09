from trading_bots.common.settings.bot import BotMainSettings


class MeanReversionSettings(BotMainSettings):
    """Mean Reversion algorithm settings."""

    sma_period: int = 50
    price_history_storage: int = 10000


mean_reversion_setting = MeanReversionSettings()
