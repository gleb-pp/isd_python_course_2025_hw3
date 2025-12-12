import logging

from sqlalchemy.orm import Session

from common.models.orders import Order
from trading_bots.common.infrastructure.db_models.orders import OrderDB, OrderType

logger = logging.getLogger(__name__)


class OrderAdapter:
    """Adapter for working with orders."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def create_order(self, order_model: Order) -> None:
        """Create a new order in the database and it."""
        order_type = (
            OrderType.BUY if order_model.order_type == "BUY" else OrderType.SELL
        )
        order_db = OrderDB(
            ticker_name=order_model.ticker_name,
            order_type=order_type,
            price=order_model.price,
            quantity=order_model.quantity,
        )
        self.db.add(order_db)

    def get_order(self, ticker_name: str) -> OrderDB | None:
        """Find the order for the provided ticker_name."""
        return self.db.query(OrderDB).filter(OrderDB.ticker_name == ticker_name).first()

    def delete_order(self, order: OrderDB) -> None:
        """Delete the provided ticker from the system."""
        self.db.delete(order)

    def get_all_orders(self) -> list[OrderDB]:
        """Get the list of all orders."""
        return self.db.query(OrderDB).all()

    def update_order_quantity(self, order: OrderDB, quantity: int) -> None:
        """Reduce the quantity of order."""
        order.quantity = quantity
        if quantity <= 0:
            self.db.delete(order)
        self.db.flush()
