from pydantic import Field

from trading_bots.common.services.models.ticker_price_info import TickerPriceInfo


class Momentum(TickerPriceInfo):
    """Fields for storing ticker momentum."""

    current_momentum: float | None = Field(default=None)
