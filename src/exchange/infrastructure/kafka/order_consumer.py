import json
from contextlib import contextmanager

from confluent_kafka import Consumer

from exchange.db import db
from exchange.services.models.orders import Order, OrderID
from exchange.services.orders import OrderService
from exchange.settings.kafka import kafka_settings

from .response_producer import ResponseProducer
from .trade_producer import TradeProducer


class OrderConsumer:
    """Kafka consumer for orders."""

    def __init__(self) -> None:
        self.consumer = Consumer(
            {
                "bootstrap.servers": kafka_settings.bootstrap_servers,
                "group.id": "stock-exchange",
                "auto.offset.reset": "earliest",
                "enable.auto.commit": False,
            }
        )
        self.trade_producer = TradeProducer()
        self.response_producer = ResponseProducer()
        self.running = False

    def start_consuming(self) -> None:
        """Start consuming messages from orders topic."""
        self.consumer.subscribe(
            [kafka_settings.orders_create_topic, kafka_settings.orders_remove_topic]
        )
        self.running = True

        while self.running:
            msg = self.consumer.poll(1.0)
            if msg is None or msg.error():
                continue
            with contextmanager(db.get_db)() as db_conn:
                order_service = OrderService(
                    db_conn, self.trade_producer, self.response_producer
                )
                data = json.loads(msg.value().decode("utf-8"))
                if msg.topic() == kafka_settings.orders_create_topic:
                    order = Order.model_validate(data)
                    order_service.create_order(order)
                    self.consumer.commit(msg)
                elif msg.topic() == kafka_settings.orders_remove_topic:
                    order_id = OrderID.model_validate(data)
                    order_service.remove_order(order_id)
                    self.consumer.commit(msg)

    def stop_consuming(self) -> None:
        """Stop the consumer gracefully."""
        self.running = False
        self.consumer.close()
