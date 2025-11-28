import enum
from datetime import UTC, datetime

from sqlalchemy import Enum, Float, ForeignKey, Integer, func
from sqlalchemy.orm import Mapped, mapped_column

from exchange.infrastructure.db_models.base import Base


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
    bot_order_id: Mapped[int] = mapped_column(Integer, nullable=False)
    exchange_order_id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True
    )
    ticker_name: Mapped[str] = mapped_column(
        ForeignKey("tickers.name", name="fk_order_ticker_name"), nullable=False
    )
    order_type: Mapped[OrderType] = mapped_column(Enum(OrderType), nullable=False)
    price: Mapped[float] = mapped_column(Float, nullable=False)
    quantity: Mapped[int] = mapped_column(Integer, nullable=False)
    bot_id: Mapped[int] = mapped_column(Integer, nullable=False)
