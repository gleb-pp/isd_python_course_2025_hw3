import json

from confluent_kafka import Producer

from common.settings.kafka import kafka_settings


class OrderProducer:
    """Kafka producer for orders."""

    def __init__(self) -> None:
        self.producer = Producer(
            {
                "bootstrap.servers": kafka_settings.bootstrap_servers,
                "message.timeout.ms": 5000,
            }
        )

    def send_create_order(self, order_data: dict) -> None:
        """Send create_order message to Kafka."""
        self.producer.produce(
            kafka_settings.orders_create_topic,
            value=json.dumps(order_data).encode("utf-8"),
        )
        self.producer.poll(0)

    def send_remove_order(self, order_data: dict) -> None:
        """Send remove_order message to Kafka."""
        self.producer.produce(
            kafka_settings.orders_remove_topic,
            value=json.dumps(order_data).encode("utf-8"),
        )
        self.producer.poll(0)
