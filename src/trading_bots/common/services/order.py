import logging

from sqlalchemy.orm import Session

from common.models.orders import Order, OrderID, Position
from trading_bots.common.infrastructure.adapters.orders import OrderAdapter
from trading_bots.common.infrastructure.db_models.orders import OrderType
from trading_bots.common.infrastructure.kafka.order_producer import OrderProducer


class OrderService:
    """Service for processing orders."""

    def __init__(
        self,
        bot_id: int,
        order_producer: OrderProducer,
        logger: logging.Logger | None = None,
    ) -> None:
        self.logger = logger or logging.getLogger(__name__)
        self.bot_id = bot_id
        self.order_producer = order_producer

    def create_order(
        self,
        ticker_name: str,
        position: Position,
        order_type: OrderType,
        db_conn: Session,
    ) -> None:
        """Create the order and send it."""
        if position.quantity <= 0:
            return
        order = Order(
            ticker_name=ticker_name,
            order_type=order_type.value,
            quantity=position.quantity,
            price=position.price,
            bot_id=self.bot_id,
        )
        order_adapter = OrderAdapter(db_conn)
        order_adapter.create_order(order)
        self.order_producer.send_create_order(order.model_dump())
        self.logger.info(
            f"📈 BOT {self.bot_id} CREATING {order_type.value} ORDER: "
            f"{position.quantity} {ticker_name} @ ${position.price:.2f}"
        )

    def remove_order(self, ticker_name: str, db_conn: Session) -> None:
        """Remove the order and send it."""
        order_adapter = OrderAdapter(db_conn)
        order_db = order_adapter.get_order(ticker_name)
        if not order_db:
            return
        order_id = OrderID(ticker_name=order_db.ticker_name, bot_id=self.bot_id)
        self.logger.info(
            f"📈 BOT {self.bot_id} REMOVING {order_db.order_type.value} ORDER: "
            f"{order_db.quantity} {ticker_name} @ ${order_db.price:.2f}"
        )
        self.order_producer.send_remove_order(
            OrderID.model_validate(order_id).model_dump()
        )
        order_adapter.delete_order(order_db)
