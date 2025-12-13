from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

import exchange.domain.exceptions.tickers as ticker_errors
from common.models.common import Success
from common.models.tickers import TickerBase
from common.settings.tickers import ticker_settings
from exchange.db import db
from exchange.di import container

router = APIRouter(
    prefix="/tickers",
    tags=["Tickers"],
)


@router.post("/")
async def create_ticker(
    db: Annotated[Session, Depends(db.get_db)],
    name: Annotated[
        str,
        Query(
            min_length=ticker_settings.min_name_length,
            max_length=ticker_settings.max_name_length,
        ),
    ],
    base_price: Annotated[float, Query(gt=0)],
    emittent: Annotated[
        str,
        Query(
            min_length=ticker_settings.min_emittent_length,
            max_length=ticker_settings.max_emittent_length,
        ),
    ],
) -> Success:
    """Create the ticket with provided name, base_price, and emittent.

    Name and Emittent must contain from 1 to 6 symbols.

    Base price must be greater than 0.
    """
    service = container.create_ticker_service(db)
    try:
        ticker_base = TickerBase(
            name=name,
            base_price=base_price,
            current_price=base_price,
            emittent=emittent,
        )
        return service.create_ticker(ticker_base)
    except ticker_errors.TickerExistsError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e)) from e


@router.delete("/{ticker_name}")
async def remove_ticker(
    ticker_name: str,
    db: Annotated[Session, Depends(db.get_db)],
) -> Success:
    """Remove the ticker with the provided name from the system."""
    service = container.create_ticker_service(db)
    try:
        return service.remove_ticker(ticker_name)
    except ticker_errors.TickerNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e)) from e


@router.get("/")
async def get_active_tickers(
    db: Annotated[Session, Depends(db.get_db)],
) -> list[TickerBase]:
    """Get the list of active tickers (that were not deleted yet)."""
    service = container.create_ticker_service(db)
    return service.get_active_tickers()
