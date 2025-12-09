import logging
from contextlib import contextmanager

from common.models.deals import DealResponse
from trading_bots.common.db import db
from trading_bots.common.infrastructure.kafka.order_producer import OrderProducer
from trading_bots.common.services.order import OrderService
from trading_bots.common.services.trading import BaseTradingService

from trading_bots.common.services.portfolio import PortfolioService
from trading_bots.common.services.price import PriceService
from .sma import SMAService

logger = logging.getLogger(__name__)


class MeanReversionTradingService(BaseTradingService):
    """Service for creating orders and processing them."""

    def __init__(self, bot_id: int, order_producer: OrderProducer) -> None:
        self.bot_id = bot_id
        self.order_service = OrderService(bot_id, order_producer)
        self.price_service = PriceService()
        self.portfolio_service = PortfolioService(
            bot_id, self.order_service, self.price_service
        )
        self.sma_service = SMAService(
            self.order_service, self.portfolio_service, self.price_service
        )

    def process_deal(self, deal_model: DealResponse) -> None:
        """Process the incoming deal received from the exchange server."""
        with contextmanager(db.get_db)() as db_conn:
            if self.bot_id in {deal_model.buyer_bot_id, deal_model.seller_bot_id}:
                self.portfolio_service.process_deal(deal_model, db_conn)
            self.sma_service.update_ticker_sma(deal_model)
            self.sma_service.analyze_sma(deal_model.ticker_name, db_conn)
            db_conn.commit()
