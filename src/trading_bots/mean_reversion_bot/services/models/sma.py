from pydantic import Field

from trading_bots.common.services.models.sma import BaseSMA


class SMA(BaseSMA):
    """Fields for storing SMA."""

    current_sma: float | None = Field(default=None)
