import json
from contextlib import contextmanager

from confluent_kafka import Consumer

from common.models.orders import OrderResponse
from exchange.settings.kafka import kafka_settings
from sma_bot.db import db
from sma_bot.services.orders import OrderService


class ResponseConsumer:
    """Kafka consumer for responses received from the exchange server."""

    def __init__(self, bot_id: int) -> None:
        self.consumer = Consumer(
            {
                "bootstrap.servers": kafka_settings.bootstrap_servers,
                "group.id": "stock-exchange",
                "auto.offset.reset": "earliest",
                "enable.auto.commit": False,
            }
        )
        self.running = False
        self.bot_id = bot_id

    def start_consuming(self) -> None:
        """Start consuming messages from the response topic."""
        self.consumer.subscribe(kafka_settings.orders_response_topic)
        self.running = True

        while self.running:
            msg = self.consumer.poll(1.0)
            if msg is None or msg.error():
                continue
            with contextmanager(db.get_db)() as db_conn:
                order_service = OrderService(db_conn, self.bot_id)
                data = json.loads(msg.value().decode("utf-8"))
                order = OrderResponse.model_validate(data)
                order_service.process_order(order)
                self.consumer.commit(msg)

    def stop_consuming(self) -> None:
        """Stop the consumer gracefully."""
        self.running = False
        self.consumer.close()
