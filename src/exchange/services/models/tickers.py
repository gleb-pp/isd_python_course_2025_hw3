from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field


class TickerBase(BaseModel):
    """Base ticker information."""

    name: Annotated[str, Field(min_length=3, max_length=80)]
    base_price: Annotated[int | None, Field(default=None, gt=0)] = None
    emittent: Annotated[str, Field(min_length=3, max_length=80)]
    model_config = ConfigDict(from_attributes=True)
