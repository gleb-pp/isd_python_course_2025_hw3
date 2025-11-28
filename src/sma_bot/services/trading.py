from sma_bot.infrastructure.kafka.order_producer import OrderProducer


class TradingService:
    """Service for creating orders and processing them."""

    def __init__(self) -> None:
        self.order_producer = OrderProducer()

    def start_trading(self) -> None:
        """Implement main bot trading strategy."""
