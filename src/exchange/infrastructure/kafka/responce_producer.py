import json

from confluent_kafka import Producer

from exchange.settings.kafka import kafka_settings


class ResponseProducer:
    """Kafka producer for responses."""

    def __init__(self) -> None:
        self.producer = Producer(
            {
                "bootstrap.servers": kafka_settings.bootstrap_servers,
                "message.timeout.ms": 5000,
            }
        )
        self.topic = kafka_settings.orders_responce_topic

    def send_responce(self, responce_data: dict) -> None:
        """Send responce message to Kafka."""
        self.producer.produce(
            self.topic, value=json.dumps(responce_data).encode("utf-8")
        )
        self.producer.poll(0)
