from common.models.orders import Order, OrderID
from exchange.infrastructure.adapters.orders import OrderAdapter
from exchange.metrics import orders_created_total, orders_removed_total
from exchange.services.deals import DealService


class OrderService:
    """Service layer for the Orders."""

    def __init__(
        self,
        order_adapter: OrderAdapter,
        deal_service: DealService,
    ) -> None:
        self.orders = order_adapter
        self.deal_service = deal_service

    def create_order(self, order_model: Order) -> None:
        """Create a new order in the system."""
        order_db = self.orders.create_order(order_model)
        orders_created_total.inc()
        self.deal_service.search_deals(order_db)

    def remove_order(self, order_id: OrderID) -> None:
        """Delete the existing order from the system."""
        order_db = self.orders.get_order(order_id)
        self.orders.delete_order(order_db)
        orders_removed_total.inc()
