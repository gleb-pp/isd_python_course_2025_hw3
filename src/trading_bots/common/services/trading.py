import logging
from abc import ABC, abstractmethod

from sqlalchemy.orm import Session

from common.models.deals import DealResponse
from trading_bots.common.services.order import OrderService
from trading_bots.common.services.portfolio import PortfolioService
from trading_bots.common.services.price import PriceService


class TradingService(ABC):
    """Service for analyzing tickers."""

    def __init__(
        self,
        order_service: OrderService,
        portfolio_service: PortfolioService,
        price_service: PriceService,
        logger: logging.Logger | None = None,
    ) -> None:
        self.order_service = order_service
        self.portfolio_service = portfolio_service
        self.price_service = price_service
        self.logger = logger or logging.getLogger(__name__)

    @abstractmethod
    def update_ticker_info(self, deal_model: DealResponse) -> None:
        """Update the ticker information with the incoming deal."""

    @abstractmethod
    def analyze_ticker(self, ticker_name: str, db_conn: Session) -> None:
        """Analyze ticker SMA and make decisions if possible."""
