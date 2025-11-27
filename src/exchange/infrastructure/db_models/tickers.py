from datetime import UTC, datetime

from sqlalchemy import Float, String, func
from sqlalchemy.orm import Mapped, mapped_column

from exchange.infrastructure.db_models.base import Base
from exchange.settings.tickers import ticker_settings


class TickerDB(Base):
    """Database model for the tickers."""

    __tablename__ = "tickers"

    created_at: Mapped[datetime] = mapped_column(
        default=lambda: datetime.now(UTC),
        server_default=func.current_timestamp(),
        comment="Дата создания записи",
    )
    name: Mapped[str] = mapped_column(
        String(ticker_settings.max_name_length), primary_key=True
    )
    base_price: Mapped[float] = mapped_column(Float, nullable=False)
    current_price: Mapped[float] = mapped_column(Float, nullable=False)
    last_trade_time: Mapped[datetime | None] = mapped_column(
        default=None, nullable=True
    )
    emittent: Mapped[str] = mapped_column(
        String(ticker_settings.max_emittent_length), nullable=False
    )
