from sqlalchemy import Float, Integer, Enum, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column
import enum

from exchange.infrastructure.db_models.base import Base

from .mixins.business_model import BusinessModel


class OrderType(enum.Enum):
    BUY = "BUY"
    SELL = "SELL"


class OrderDB(Base, BusinessModel):
    """Database model for the orders."""

    __tablename__ = "orders"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    ticker_name: Mapped[str] = mapped_column(
        ForeignKey("tickers.name", name="fk_order_ticker_name"),
        nullable=False
    )
    order_type: Mapped[OrderType] = mapped_column(Enum(OrderType), nullable=False)
    price: Mapped[float] = mapped_column(Float, nullable=False)
    quantity: Mapped[int] = mapped_column(Integer, nullable=False)

    __table_args__ = (
        
    )