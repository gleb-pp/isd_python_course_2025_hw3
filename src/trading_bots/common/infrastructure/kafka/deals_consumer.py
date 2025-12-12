import json
import logging

from confluent_kafka import Consumer

from common.models.deals import DealResponse
from common.settings.kafka import kafka_settings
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
        self.trading_service = trading_service

    def start_consuming(self) -> None:
        """Start consuming messages from the deals topic."""
        self.consumer.subscribe([kafka_settings.deals_topic])
        self.running = True

        while self.running:
            try:
                msg = self.consumer.poll(1.0)
                if msg is None or msg.error():
                    continue
                data = json.loads(msg.value().decode("utf-8"))
                deal = DealResponse.model_validate(data)
                self.trading_service.process_deal(deal)
                self.consumer.commit(msg)
            except Exception:
                self.logger.exception("Error processing message")

    def stop_consuming(self) -> None:
        """Stop the consumer gracefully."""
        self.running = False
        self.consumer.close()
