from pydantic import BaseModel, Field


class SMA(BaseModel):
    """Fields for storing SMA."""

    prices: list[float] = Field(default=[])
    current_sma: float | None = Field(default=None)
