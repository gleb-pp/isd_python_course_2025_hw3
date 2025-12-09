from sqlalchemy.orm import Session

from trading_bots.common.infrastructure.db_models.tickers import TickerDB


class TickerAdapter:
    """Adapter for working with tickers."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def get_ticker(self, ticker_name: str) -> TickerDB | None:
        """Get the ticker info."""
        return (
            self.db.query(TickerDB).filter(TickerDB.ticker_name == ticker_name).first()
        )

    def get_all_tickers(self) -> list[TickerDB]:
        """Get the list of all tickers."""
        return self.db.query(TickerDB).all()

    def add_tickers(self, ticker_name: str, quantity: int) -> None:
        """Add new tickers to the database."""
        ticker_db = (
            self.db.query(TickerDB).filter(TickerDB.ticker_name == ticker_name).first()
        )
        if not ticker_db:
            ticker_db = TickerDB(
                ticker_name=ticker_name,
                quantity=quantity,
            )
            self.db.add(ticker_db)
        else:
            ticker_db.quantity += quantity

    def take_tickers(self, ticker_name: str, quantity: int) -> None:
        """Take tickers from the database."""
        ticker_db = (
            self.db.query(TickerDB).filter(TickerDB.ticker_name == ticker_name).first()
        )
        if not ticker_db:
            return
        if ticker_db.quantity - quantity <= 0:
            self.db.delete(ticker_db)
            return
        ticker_db.quantity -= quantity
        return
