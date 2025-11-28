import json

from confluent_kafka import Producer

from exchange.settings.kafka import kafka_settings


class OrderProducer:
    """Kafka producer for orders."""

    def __init__(self) -> None:
        self.producer = Producer(
            {
                "bootstrap.servers": kafka_settings.bootstrap_servers,
                "message.timeout.ms": 5000,
            }
        )
        self.topic = kafka_settings.orders_create_topic

    def send_order(self, order_data: dict) -> None:
        """Send order to Kafka."""
        self.producer.produce(self.topic, value=json.dumps(order_data).encode("utf-8"))
        self.producer.poll(0)
