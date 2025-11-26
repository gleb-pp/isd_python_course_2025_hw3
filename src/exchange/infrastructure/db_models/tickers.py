from datetime import datetime

from sqlalchemy import Float, String
from sqlalchemy.orm import Mapped, mapped_column

from exchange.infrastructure.db_models.base import Base
from exchange.settings.tickers import ticker_settings

from .mixins.business_model import BusinessModel


class TickerDB(Base, BusinessModel):
    """Database model for the tickers."""

    __tablename__ = "tickers"

    name: Mapped[str] = mapped_column(
        String(ticker_settings.max_name_lenght), primary_key=True
    )
    base_price: Mapped[float] = mapped_column(Float, nullable=False)
    current_price: Mapped[float] = mapped_column(Float, nullable=False)
    last_trade_time: Mapped[datetime | None] = mapped_column(
        default=None, nullable=True
    )
    emittent: Mapped[str] = mapped_column(
        String(ticker_settings.max_emittent_length), nullable=False
    )
