from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from common.settings.tickers import ticker_settings


class OrderID(BaseModel):
    """Base order identifier."""

    ticker_name: str = Field(
        min_length=ticker_settings.min_name_length,
        max_length=ticker_settings.max_name_length,
    )
    bot_id: int = Field(gt=0)
    model_config = ConfigDict(from_attributes=True)


class Order(OrderID):
    """Main order information."""

    order_type: Literal["SELL", "BUY"]
    price: float = Field(gt=0)
    quantity: int = Field(gt=0)
