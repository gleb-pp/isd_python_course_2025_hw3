from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field

from exchange.settings.tickers import ticker_settings


class TickerBase(BaseModel):
    """Base ticker information."""

    name: Annotated[
        str,
        Field(
            min_length=ticker_settings.min_name_lenght,
            max_length=ticker_settings.max_name_lenght,
        ),
    ]
    base_price: Annotated[float, Field(gt=0)]
    emittent: Annotated[
        str,
        Field(
            min_length=ticker_settings.min_emittent_length,
            max_length=ticker_settings.max_emittent_length,
        ),
    ]
    model_config = ConfigDict(from_attributes=True)
