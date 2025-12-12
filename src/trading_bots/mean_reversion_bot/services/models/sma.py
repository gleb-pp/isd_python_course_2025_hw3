from pydantic import Field

from trading_bots.common.services.models.ticker_price_info import TickerPriceInfo


class SMA(TickerPriceInfo):
    """Fields for storing ticker SMA."""

    current_sma: float | None = Field(default=None)
