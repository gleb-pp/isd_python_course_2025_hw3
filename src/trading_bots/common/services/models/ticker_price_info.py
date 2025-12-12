from pydantic import BaseModel, Field


class TickerPriceInfo(BaseModel):
    """Fields for storing ticker info."""

    prices: list[float] = Field(default=[])
