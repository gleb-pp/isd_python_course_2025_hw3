import enum

from sqlalchemy import Enum, Float, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from common.settings.tickers import ticker_settings
from trading_bots.common.infrastructure.db_models.base import Base


class OrderType(enum.Enum):
    """Types of order operations."""

    BUY = "BUY"
    SELL = "SELL"


class OrderDB(Base):
    """Database model for the orders."""

    __tablename__ = "orders"

    ticker_name: Mapped[str] = mapped_column(
        String(ticker_settings.max_name_length), primary_key=True
    )
    order_type: Mapped[OrderType] = mapped_column(Enum(OrderType), nullable=False)
    price: Mapped[float] = mapped_column(Float, nullable=False)
    quantity: Mapped[int] = mapped_column(Integer, nullable=False)
