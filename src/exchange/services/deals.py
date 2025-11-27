from exchange.infrastructure.kafka.producer import TradeProducer
from exchange.infrastructure.adapters.order_adapter import OrderAdapter

class DealService:
    """Service layer for the Deals."""

    def __init__(self, orders: OrderAdapter, trade_producer: TradeProducer):
        self.orders = orders
        self.trade_producer = trade_producer
    
    def check_orders(self) -> None:
        """Check if there are some orders to process."""
        pass
