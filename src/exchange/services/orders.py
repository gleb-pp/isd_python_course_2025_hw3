from sqlalchemy.orm import Session

from exchange.infrastructure.adapters.order_adapter import OrderAdapter
from exchange.infrastructure.kafka.trade_producer import TradeProducer
from exchange.infrastructure.kafka.responce_producer import ResponseProducer
from exchange.services.deals import DealService
from exchange.services.models.orders import Order, OrderID, OrderResponce


class OrderService:
    """Service layer for the Orders."""

    def __init__(
        self,
        db: Session,
        trade_producer: TradeProducer,
        response_producer: ResponseProducer,
    ) -> None:
        self.db = db
        self.orders = OrderAdapter(db)
        self.response_producer = response_producer
        self.deal_service = DealService(self.orders, trade_producer)

    def create_order(self, order_model: Order) -> None:
        """Create a new order in the system."""
        order_db = self.orders.create_order(order_model)
        self.response_producer.send_responce(
            OrderResponce.model_validate(order_db).model_dump()
        )
        self.deal_service.search_deals(order_db)
        self.db.commit()

    def remove_order(self, order_id: OrderID) -> None:
        """Delete the existing order from the system."""
        order_db = self.orders.get_order(order_id)
        self.orders.delete_order(order_db)
        self.db.commit()
