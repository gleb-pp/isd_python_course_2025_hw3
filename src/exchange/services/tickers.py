from sqlalchemy.orm import Session

from common.models.common import Success
from common.models.tickers import TickerBase
from exchange.infrastructure.adapters.tickers import TickerAdapter


class TickerService:
    """Service layer for the Tickers."""

    def __init__(
        self,
        db: Session,
        ticker_adapter: TickerAdapter,
    ) -> None:
        self.db = db
        self.tickers = ticker_adapter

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
        """Get the list of available tickers in the system."""
        tickers = self.tickers.get_active_tickers()
        return [TickerBase.model_validate(tick) for tick in tickers]
