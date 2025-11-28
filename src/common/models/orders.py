from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from exchange.settings.tickers import ticker_settings


class OrderID(BaseModel):
    """Base order identifier."""

    exchange_order_id: int = Field(gt=0)
    bot_id: int = Field(gt=0)
    model_config = ConfigDict(from_attributes=True)


class OrderInfo(BaseModel):
    """Main order information."""

    ticker_name: str = Field(
        min_length=ticker_settings.min_name_length,
        max_length=ticker_settings.max_name_length,
    )
    order_type: Literal["SELL", "BUY"]
    price: float = Field(gt=0)
    quantity: int = Field(gt=0)
    bot_id: int = Field(gt=0)
    model_config = ConfigDict(from_attributes=True)


class Order(OrderInfo):
    """Order information."""

    bot_order_id: int


class OrderResponse(BaseModel):
    """Order model for kafka response."""

    exchange_order_id: int = Field(gt=0)
    bot_order_id: int
    bot_id: int = Field(gt=0)
    model_config = ConfigDict(from_attributes=True)
