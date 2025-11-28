from sqlalchemy import asc, desc
from sqlalchemy.orm import Session

import exchange.domain.exceptions.orders as order_errors
from common.models.orders import Order, OrderID
from exchange.infrastructure.db_models.orders import OrderDB, OrderType


class OrderAdapter:
    """Adapter for working with tickers."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def create_order(self, order_model: Order) -> OrderDB:
        """Create a new order in the database and it."""
        order_type = (
            OrderType.BUY if order_model.order_type == "BUY" else OrderType.SELL
        )
        order_db = OrderDB(
            bot_order_id=order_model.bot_order_id,
            ticker_name=order_model.ticker_name,
            order_type=order_type,
            price=order_model.price,
            quantity=order_model.quantity,
            bot_id=order_model.bot_id,
        )
        self.db.add(order_db)
        self.db.flush()
        return order_db

    def get_order(self, order_id: OrderID) -> OrderDB:
        """Find the order with the provided id from the provided bot."""
        order = (
            self.db.query(OrderDB)
            .filter(
                OrderDB.exchange_order_id == order_id.exchange_order_id,
                OrderDB.bot_id == order_id.bot_id,
            )
            .first()
        )
        if not order:
            raise order_errors.OrderNotFoundError(
                order_id.exchange_order_id, order_id.bot_id
            )
        return order

    def get_sell_orders_less_than(self, new_price: float) -> list[OrderDB]:
        """Get all the 'sell' orders with price less than the provided number."""
        return (
            self.db.query(OrderDB)
            .filter(OrderDB.order_type == OrderType.SELL, OrderDB.price <= new_price)
            .order_by(asc(OrderDB.price))
            .all()
        )

    def get_buy_orders_greater_than(self, new_price: float) -> list[OrderDB]:
        """Get all the 'buy' orders with price greater than the provided number."""
        return (
            self.db.query(OrderDB)
            .filter(OrderDB.order_type == OrderType.BUY, OrderDB.price >= new_price)
            .order_by(desc(OrderDB.price))
            .all()
        )

    def delete_order(self, order: OrderDB) -> None:
        """Delete the provided ticker from the system."""
        self.db.delete(order)
