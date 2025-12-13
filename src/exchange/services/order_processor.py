import json
import logging
from collections.abc import Callable

from confluent_kafka import Message
from sqlalchemy.orm import Session

from common.models.orders import Order, OrderID
from common.settings.kafka import kafka_settings
from exchange.infrastructure.kafka.deals_producer import DealsProducer
from exchange.services.orders import OrderService


class OrderProcessor:
    """Service to process the incoming orders."""

    def __init__(
        self,
        deals_producer: DealsProducer,
        create_order_service: Callable[[Session, DealsProducer], OrderService],
        logger: logging.Logger | None = None,
    ) -> None:
        self.deals_producer = deals_producer
        self.create_order_service = create_order_service
        self.logger = logger or logging.getLogger(__name__)

    def process_message(
        self,
        msg: Message,
        db_conn: Session,
    ) -> bool:
        """Get the message from kafka and process it."""
        order_service = self.create_order_service(
            db_conn,
            self.deals_producer,
        )
        data = json.loads(msg.value().decode("utf-8"))
        try:
            match msg.topic():
                case kafka_settings.orders_create_topic:
                    order = Order.model_validate(data)
                    order_service.create_order(order)
                    db_conn.commit()
                    return True
                case kafka_settings.orders_remove_topic:
                    order_id = OrderID.model_validate(data)
                    order_service.remove_order(order_id)
                    db_conn.commit()
                    return True
                case _:
                    self.logger.error(f"Unknown topic: {msg.topic()}")
                    return False
        except Exception:
            self.logger.exception("Error processing order message")
            db_conn.rollback()
            return False
