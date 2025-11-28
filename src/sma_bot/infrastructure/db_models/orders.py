import enum
from datetime import UTC, datetime

from sqlalchemy import Boolean, Enum, Float, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column

from exchange.settings.tickers import ticker_settings
from sma_bot.infrastructure.db_models.base import Base


class OrderType(enum.Enum):
    """Types of order operations."""

    BUY = "BUY"
    SELL = "SELL"


class OrderDB(Base):
    """Database model for the orders."""

    __tablename__ = "orders"

    created_at: Mapped[datetime] = mapped_column(
        default=lambda: datetime.now(UTC),
        server_default=func.current_timestamp(),
        comment="Дата создания записи",
    )
    bot_order_id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True
    )
    exchange_order_id: Mapped[int | None] = mapped_column(Integer)
    ticker_name: Mapped[str] = mapped_column(
        String(ticker_settings.max_name_length), nullable=False
    )
    order_type: Mapped[OrderType] = mapped_column(Enum(OrderType), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    price: Mapped[float] = mapped_column(Float, nullable=False)
    quantity: Mapped[int] = mapped_column(Integer, nullable=False)
    bot_id: Mapped[int] = mapped_column(Integer, nullable=False)
