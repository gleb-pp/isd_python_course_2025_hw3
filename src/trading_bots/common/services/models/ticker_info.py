from pydantic import BaseModel, Field


class BaseTickerInfo(BaseModel):
    """Fields for storing ticker info."""

    prices: list[float] = Field(default=[])
