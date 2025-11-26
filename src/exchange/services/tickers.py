from sqlalchemy.orm import Session

from src.exchange.infrastructure.adapters.ticker_adapter import TickerAdapter
from src.exchange.services.models.common import Success
from src.exchange.services.models.tickers import TickerBase


class TickerService:
    """Service layer for the Tickers."""

    def __init__(self, db: Session) -> None:
        self.db = db
        self.tickers = TickerAdapter(db)

    def create_ticker(self, ticker_base: TickerBase) -> Success:
        """Create a new ticker."""
        self.tickers.create_ticker(ticker_base)
        self.db.commit()
        return Success(success=True)

    def remove_ticker(self, name: str) -> Success:
        """Remove the ticker with the provided name."""
        ticker = self.tickers.get_ticker(name)
        self.tickers.delete_ticker(ticker)
        self.db.commit()
        return Success(success=True)

    def get_active_tickers(self) -> list[TickerBase]:
        """Get the list of available tickers in the system"""
        tickers = self.tickers.get_active_tickers()
        return [TickerBase.model_validate(tick) for tick in tickers]
