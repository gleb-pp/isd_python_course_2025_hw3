from abc import ABC, abstractmethod

from common.models.deals import DealResponse
from trading_bots.common.infrastructure.kafka.order_producer import OrderProducer


class BaseTradingService(ABC):
    """Service for creating orders and processing them."""

    @abstractmethod
    def __init__(self, bot_id: int, order_producer: OrderProducer) -> None:
        pass

    @abstractmethod
    def process_deal(self, deal_model: DealResponse) -> None:
        """Process the incoming deal received from the exchange server."""
