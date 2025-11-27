from datetime import UTC, datetime

from sqlalchemy import Float, ForeignKey, Integer, func
from sqlalchemy.orm import Mapped, mapped_column

from exchange.infrastructure.db_models.base import Base


class DealDB(Base):
    """Database model for the deals."""

    __tablename__ = "orders"

    created_at: Mapped[datetime] = mapped_column(
        default=lambda: datetime.now(UTC),
        server_default=func.current_timestamp(),
        comment="Дата создания записи",
    )
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    ticker_name: Mapped[str] = mapped_column(
        ForeignKey("tickers.name", name="fk_order_ticker_name"), nullable=False
    )
    price: Mapped[float] = mapped_column(Float, nullable=False)
    quantity: Mapped[int] = mapped_column(Integer, nullable=False)
    seller_bot_id: Mapped[int] = mapped_column(Integer, nullable=False)
    buyer_bot_id: Mapped[int] = mapped_column(Integer, nullable=False)
