import logging
from contextlib import contextmanager

from confluent_kafka import Consumer

from common.settings.kafka import kafka_settings
from exchange.db import db
from exchange.services.order_processor import OrderProcessor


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
        self.order_processor = OrderProcessor()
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
                    if self.order_processor.process_message(msg, db_conn):
                        self.consumer.commit(msg)
            except Exception:
                self.logger.exception("Error processing message")

    def stop_consuming(self) -> None:
        """Stop the consumer gracefully."""
        self.running = False
        self.consumer.close()
