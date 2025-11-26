from sqlalchemy import exists
from sqlalchemy.orm import Session

import exchange.domain.exceptions.tickers as ticker_errors
from exchange.infrastructure.db_models.tickers import TickerDB
from exchange.services.models.tickers import TickerBase


class TickerAdapter:
    """Adapter for working with tickers."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def create_ticker(self, ticker_base: TickerBase) -> TickerDB:
        """Create a new event in the database and return its ID."""
        self._assert_event_not_exits(ticker_base.name)
        ticker = TickerDB(
            name=ticker_base.name,
            base_price=ticker_base.base_price,
            current_price=ticker_base.current_price,
            emittent=ticker_base.emittent,
        )
        self.db.add(ticker)
        self.db.flush()
        return ticker

    def get_ticker(self, name: str) -> TickerDB:
        """Find the ticker with the provided name in the system."""
        ticker = self.db.query(TickerDB).filter(TickerDB.name == name).first()
        if not ticker:
            raise ticker_errors.TickerNotFoundError(name)
        return ticker

    def delete_ticker(self, ticker: TickerDB) -> None:
        """Delete the provided ticker from the system."""
        self.db.delete(ticker)

    def get_active_tickers(self) -> list[TickerDB]:
        """Get all the tickers that were not yet deleted."""
        return self.db.query(TickerDB).filter(TickerDB.is_deleted.is_not(True)).all()

    def _assert_event_not_exits(self, name: str) -> None:
        """Verify that the event with such name does not exist."""
        already_exists = self.db.query(exists().where(TickerDB.name == name)).scalar()
        if already_exists:
            raise ticker_errors.TickerExistsError(name)
