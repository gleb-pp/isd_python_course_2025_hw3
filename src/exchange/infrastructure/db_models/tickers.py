from sqlalchemy import Float, String
from sqlalchemy.orm import Mapped, mapped_column

from src.exchange.infrastructure.db_models.base import Base
from .mixins.business_model import BusinessModel


class TickerDB(Base, BusinessModel):
    """Database model for the tickers."""

    __tablename__ = "tickers"

    name: Mapped[str] = mapped_column(String(80), primary_key=True)
    base_price: Mapped[float] = mapped_column(Float, nullable=False)
    emittent: Mapped[str] = mapped_column(String(80), nullable=False)
