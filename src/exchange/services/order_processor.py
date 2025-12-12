import json

from confluent_kafka import Message
from sqlalchemy.orm import Session

from common.models.orders import Order, OrderID
from common.settings.kafka import kafka_settings
from exchange.infrastructure.kafka.deals_producer import DealsProducer

from .orders import OrderService


class OrderProcessor:
    """Service to process the incoming orders."""

    def __init__(self) -> None:
        self.deals_producer = DealsProducer()

    def process_message(self, msg: Message, db_conn: Session) -> bool:
        """Get the message from kafka and process it."""
        order_service = OrderService(db_conn, self.deals_producer)
        data = json.loads(msg.value().decode("utf-8"))
        if msg.topic() == kafka_settings.orders_create_topic:
            order = Order.model_validate(data)
            order_service.create_order(order)
            return True
        if msg.topic() == kafka_settings.orders_remove_topic:
            order_id = OrderID.model_validate(data)
            order_service.remove_order(order_id)
            return True
        return False
