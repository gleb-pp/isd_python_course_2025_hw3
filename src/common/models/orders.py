from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from exchange.settings.tickers import ticker_settings


class OrderID(BaseModel):
    """Base order identifier."""

    id: int = Field(gt=0)
    bot_id: int = Field(gt=0)
    model_config = ConfigDict(from_attributes=True)


class Order(BaseModel):
    """Order information."""

    ticker_name: str = Field(
        min_length=ticker_settings.min_name_length,
        max_length=ticker_settings.max_name_length,
    )
    order_type: Literal["SELL", "BUY"]
    price: float = Field(gt=0)
    quantity: int = Field(gt=0)
    bot_id: int = Field(gt=0)
    model_config = ConfigDict(from_attributes=True)


class OrderResponse(BaseModel):
    """Order model for kafka response."""

    id: int = Field(gt=0)
    status: Literal["CREATED", "DELETED"]
    bot_id: int = Field(gt=0)
    ticker_name: str = Field(
        min_length=ticker_settings.min_name_length,
        max_length=ticker_settings.max_name_length,
    )
    order_type: Literal["SELL", "BUY"]
    price: float = Field(gt=0)
    quantity: int = Field(gt=0)
    model_config = ConfigDict(from_attributes=True)
