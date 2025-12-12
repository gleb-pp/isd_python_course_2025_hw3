import logging
from contextlib import contextmanager

from confluent_kafka import Consumer

from common.settings.kafka import kafka_settings
from trading_bots.common.db import db
from trading_bots.common.services.deal_processor import DealProcessor
from trading_bots.common.services.manager import DealService


class DealsConsumer:
    """Kafka consumer for deals received from the exchange server."""

    def __init__(
        self, trading_service: DealService, logger: logging.Logger | None = None
    ) -> None:
        self.logger = logger or logging.getLogger(__name__)
        self.consumer = Consumer(
            {
                "bootstrap.servers": kafka_settings.bootstrap_servers,
                "group.id": "stock-exchange",
                "auto.offset.reset": "earliest",
                "enable.auto.commit": False,
            }
        )
        self.deal_processor = DealProcessor(trading_service)

    def start_consuming(self) -> None:
        """Start consuming messages from the deals topic."""
        self.consumer.subscribe([kafka_settings.deals_topic])
        self.running = True

        while self.running:
            try:
                msg = self.consumer.poll(1.0)
                if msg is None or msg.error():
                    continue
                with contextmanager(db.get_db)() as db_conn:
                    if self.deal_processor.process_kafka_deal(msg, db_conn):
                        self.consumer.commit(msg)
            except Exception:
                self.logger.exception("Error processing message")

    def stop_consuming(self) -> None:
        """Stop the consumer gracefully."""
        self.running = False
        self.consumer.close()
