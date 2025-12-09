from pydantic import Field

from trading_bots.common.services.models.sma import BaseSMA


class SMA(BaseSMA):
    """Fields for storing SMA."""

    old_long_sma: float | None = Field(default=None)
    long_sma: float | None = Field(default=None)
    old_short_sma: float | None = Field(default=None)
    short_sma: float | None = Field(default=None)
