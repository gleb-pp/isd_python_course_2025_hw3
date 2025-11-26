from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field


class TickerBase(BaseModel):
    """Base ticker information."""

    name: Annotated[str, Field(min_length=1, max_length=6)]
    base_price: Annotated[float, Field(gt=0)]
    emittent: Annotated[str, Field(min_length=3, max_length=80)]
    model_config = ConfigDict(from_attributes=True)
