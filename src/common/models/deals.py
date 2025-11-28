from datetime import datetime

from pydantic import BaseModel, ConfigDict


class Deal(BaseModel):
    """Base deal information."""

    ticker_name: str
    price: float
    quantity: int
    seller_bot_id: int
    buyer_bot_id: int
    model_config = ConfigDict(from_attributes=True)


class DealResponse(Deal):
    """Deal model for kafka response."""

    id: int
    created_at: datetime
