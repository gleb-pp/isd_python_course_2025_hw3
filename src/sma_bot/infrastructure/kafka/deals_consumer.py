import json
from contextlib import contextmanager

from confluent_kafka import Consumer

from common.models.deals import DealResponse
from exchange.settings.kafka import kafka_settings
from sma_bot.db import db
from sma_bot.services.deals import DealService


class DealsConsumer:
    """Kafka consumer for deals received from the exchange server."""

    def __init__(self, bot_id: int) -> None:
        self.consumer = Consumer(
            {
                "bootstrap.servers": kafka_settings.bootstrap_servers,
                "group.id": "stock-exchange",
                "auto.offset.reset": "earliest",
                "enable.auto.commit": False,
            }
        )
        self.bot_id = bot_id
        self.running = False

    def start_consuming(self) -> None:
        """Start consuming messages from the response topic."""
        self.consumer.subscribe(kafka_settings.deals_topic)
        self.running = True

        while self.running:
            msg = self.consumer.poll(1.0)
            if msg is None or msg.error():
                continue
            with contextmanager(db.get_db)() as db_conn:
                deal_service = DealService(db_conn, self.bot_id)
                data = json.loads(msg.value().decode("utf-8"))
                deal = DealResponse.model_validate(data)
                deal_service.process_deal(deal)
                self.consumer.commit(msg)

    def stop_consuming(self) -> None:
        """Stop the consumer gracefully."""
        self.running = False
        self.consumer.close()
