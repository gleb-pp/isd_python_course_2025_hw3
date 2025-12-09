from trading_bots.common.settings.bot import BotMainSettings


class MomentumSettings(BotMainSettings):
    """Momentum algorithm settings."""

    price_periods: int = 100
    upper_band: float = 5.0
    lower_band: float = -5.0


momentum_settings = MomentumSettings()
