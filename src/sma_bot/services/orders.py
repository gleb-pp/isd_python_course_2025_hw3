from sqlalchemy.orm import Session

from common.models.orders import OrderResponse
from sma_bot.infrastructure.adapters.order_adapter import OrderAdapter


class OrderService:
    """Service for processing the incoming order ids."""

    def __init__(self, db: Session, bot_id: int) -> None:
        self.db = db
        self.orders = OrderAdapter(db)
        self.bot_id = bot_id

    def process_order(self, order: OrderResponse) -> None:
        """Process incoming order and update its server id."""
        if order.bot_id == self.bot_id:
            order_db = self.orders.get_order(order.bot_order_id)
            order_db.exchange_order_id = order.exchange_order_id
            order_db.is_active = True
            self.db.commit()
