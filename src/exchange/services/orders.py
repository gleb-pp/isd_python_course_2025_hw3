from exchange.services.models.orders import Order, OrderID
from exchange.infrastructure.adapters.order_adapter import OrderAdapter
from exchange.infrastructure.kafka.producer import TradeProducer
from exchange.services.deals import DealService
from sqlalchemy.orm import Session

class OrderService:
    """Service layer for the Orders."""

    def __init__(self, db: Session, trade_producer: TradeProducer):
        self.db = db
        self.orders = OrderAdapter(db)
        self.deal_service = DealService(self.orders, trade_producer)
    
    def create_order(self, order: Order) -> None:
        """Create a new order in the system."""
        self.orders.create_order(order)
        self.deal_service.check_orders()
        self.db.commit()
        
    def remove_order(self, order_id: OrderID) -> None:
        """Delete the existing order from the system."""
        order = self.orders.get_order(order_id.id)
        self.orders.delete_order(order)
        self.db.commit()
