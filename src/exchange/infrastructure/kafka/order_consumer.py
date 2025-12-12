import json
import logging
from contextlib import contextmanager

from confluent_kafka import Consumer

from common.models.orders import Order, OrderID
from common.settings.kafka import kafka_settings
from exchange.db import db
from exchange.services.orders import OrderService

from .deals_producer import DealsProducer


class OrderConsumer:
    """Kafka consumer for orders."""

    def __init__(self, logger: logging.Logger | None = None) -> None:
        self.logger = logger or logging.getLogger(__name__)
        self.consumer = Consumer(
            {
                "bootstrap.servers": kafka_settings.bootstrap_servers,
                "group.id": "stock-exchange",
                "auto.offset.reset": "earliest",
                "enable.auto.commit": False,
            }
        )
        self.deals_producer = DealsProducer()
        self.running = False

    def start_consuming(self) -> None:
        """Start consuming messages from orders topic."""
        self.consumer.subscribe(
            [kafka_settings.orders_create_topic, kafka_settings.orders_remove_topic]
        )
        self.running = True

        while self.running:
            try:
                msg = self.consumer.poll(1.0)
                if msg is None or msg.error():
                    continue
                with contextmanager(db.get_db)() as db_conn:
                    order_service = OrderService(db_conn, self.deals_producer)
                    data = json.loads(msg.value().decode("utf-8"))
                    if msg.topic() == kafka_settings.orders_create_topic:
                        order = Order.model_validate(data)
                        order_service.create_order(order)
                        self.consumer.commit(msg)
                    elif msg.topic() == kafka_settings.orders_remove_topic:
                        order_id = OrderID.model_validate(data)
                        order_service.remove_order(order_id)
                        self.consumer.commit(msg)
            except Exception:
                self.logger.exception("Error processing message")

    def stop_consuming(self) -> None:
        """Stop the consumer gracefully."""
        self.running = False
        self.consumer.close()
