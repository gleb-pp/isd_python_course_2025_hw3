from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

import exchange.domain.exceptions.tickers as ticker_errors
from exchange.db import get_db
from exchange.services.models.common import Success
from exchange.services.models.tickers import TickerBase
from exchange.services.tickers import TickerService

router = APIRouter(
    prefix="/tickers",
    tags=["Tickers"],
)


@router.post("/")
async def create_ticker(
    ticker_base: TickerBase,
    db: Annotated[Session, Depends(get_db)],
) -> Success:
    """Create the ticket with provided name, base_price, and emittent.

    Name and Emittent must contain from 3 to 80 symbols.

    Base price must be greater than 0.
    """
    service = TickerService(db)
    try:
        return service.create_ticker(ticker_base)
    except ticker_errors.TickerExistsError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e)) from e


@router.delete("/{ticker_name}")
async def remove_ticker(
    ticker_name: str,
    db: Annotated[Session, Depends(get_db)],
) -> Success:
    """Remove the ticker with the provided name from the system."""
    service = TickerService(db)
    try:
        return service.remove_ticker(ticker_name)
    except ticker_errors.TickerNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e)) from e


@router.get("/")
async def get_active_tickers(
    db: Annotated[Session, Depends(get_db)],
) -> list[TickerBase]:
    """Get the list of active tickers (that were not deleted yet)."""
    service = TickerService(db)
    return service.get_active_tickers()
