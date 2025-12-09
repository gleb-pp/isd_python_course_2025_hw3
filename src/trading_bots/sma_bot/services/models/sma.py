from pydantic import Field

from trading_bots.common.services.models.ticker_info import BaseTickerInfo


class SMA(BaseTickerInfo):
    """Fields for storing ticker SMA."""

    old_long_sma: float | None = Field(default=None)
    long_sma: float | None = Field(default=None)
    old_short_sma: float | None = Field(default=None)
    short_sma: float | None = Field(default=None)
