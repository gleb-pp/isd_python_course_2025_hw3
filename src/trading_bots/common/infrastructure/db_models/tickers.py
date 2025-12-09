from sqlalchemy import Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from common.settings.tickers import ticker_settings
from trading_bots.common.infrastructure.db_models.base import Base


class TickerDB(Base):
    """Database model for the tickers that bot is owning right now."""

    __tablename__ = "ticker"

    ticker_name: Mapped[str] = mapped_column(
        String(ticker_settings.max_name_length), primary_key=True
    )
    quantity: Mapped[int] = mapped_column(Integer, nullable=False)
