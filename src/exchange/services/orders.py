from sqlalchemy.orm import Session

from common.models.orders import Order, OrderID
from exchange.infrastructure.adapters.order_adapter import OrderAdapter
from exchange.infrastructure.kafka.deals_producer import DealsProducer
from exchange.services.deals import DealService


class OrderService:
    """Service layer for the Orders."""

    def __init__(
        self,
        db: Session,
        deals_producer: DealsProducer,
    ) -> None:
        self.db = db
        self.orders = OrderAdapter(db)
        self.deal_service = DealService(self.orders, deals_producer)

    def create_order(self, order_model: Order) -> None:
        """Create a new order in the system."""
        order_db = self.orders.create_order(order_model)
        self.deal_service.search_deals(order_db)
        self.db.commit()

    def remove_order(self, order_id: OrderID) -> None:
        """Delete the existing order from the system."""
        order_db = self.orders.get_order(order_id)
        self.orders.delete_order(order_db)
        self.db.commit()
