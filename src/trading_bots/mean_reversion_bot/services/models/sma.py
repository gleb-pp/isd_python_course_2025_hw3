from pydantic import Field

from trading_bots.common.services.models.ticker_info import BaseTickerInfo


class SMA(BaseTickerInfo):
    """Fields for storing ticker SMA."""

    current_sma: float | None = Field(default=None)
