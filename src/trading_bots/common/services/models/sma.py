from pydantic import BaseModel, Field


class BaseSMA(BaseModel):
    """Fields for storing SMA."""

    prices: list[float] = Field(default=[])
