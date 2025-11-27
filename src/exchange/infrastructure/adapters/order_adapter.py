from sqlalchemy.orm import Session
from exchange.services.models.orders import Order
from exchange.infrastructure.db_models.orders import OrderDB, OrderType
import exchange.domain.exceptions.orders as order_errors

class OrderAdapter:
    """Adapter for working with tickers."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def create_order(self, order_data: Order) -> OrderDB:
        """Create a new order in the database and it."""
        order_type = OrderType.BUY if order_data.order_type == "BUY" else OrderType.SELL
        order_db = OrderDB(
            ticker_name=order_data.ticker_name,
            order_type=order_type,
            price=order_data.price,
            quantity=order_data.quantity
        )
        self.db.add(order_db)
        self.db.flush()
        return order_db

    def get_order(self, order_id: int) -> OrderDB:
        """Find the order with the provided id in the system."""
        order = self.db.query(OrderDB).filter(OrderDB.id == order_id).first()
        if not order:
            raise order_errors.OrderNotFoundError(order_id)
        return order

    def delete_order(self, order: OrderDB) -> None:
        """Delete the provided ticker from the system."""
        self.db.delete(order)
