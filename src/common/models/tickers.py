from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from exchange.settings.tickers import ticker_settings


class TickerBase(BaseModel):
    """Base ticker information."""

    name: str = Field(
        min_length=ticker_settings.min_name_length,
        max_length=ticker_settings.max_name_length,
    )
    base_price: float = Field(gt=0)
    current_price: float = Field(gt=0)
    last_trade_time: datetime | None = Field(default=None)
    emittent: str = Field(
        min_length=ticker_settings.min_emittent_length,
        max_length=ticker_settings.max_emittent_length,
    )
    model_config = ConfigDict(from_attributes=True)
