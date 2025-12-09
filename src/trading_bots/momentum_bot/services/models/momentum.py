from pydantic import Field

from trading_bots.common.services.models.ticker_info import BaseTickerInfo


class Momentum(BaseTickerInfo):
    """Fields for storing ticker momentum."""

    current_momentum: float | None = Field(default=None)
