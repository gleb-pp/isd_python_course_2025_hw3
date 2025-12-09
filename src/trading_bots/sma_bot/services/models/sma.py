from pydantic import BaseModel, Field


class SMA(BaseModel):
    """Fields for storing SMA."""

    prices: list[float] = Field(default=[])
    old_long_sma: float | None = Field(default=None)
    long_sma: float | None = Field(default=None)
    old_short_sma: float | None = Field(default=None)
    short_sma: float | None = Field(default=None)
