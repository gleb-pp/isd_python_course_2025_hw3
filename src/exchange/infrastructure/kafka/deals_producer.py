import json

from confluent_kafka import Producer

from exchange.settings.kafka import kafka_settings


class DealsProducer:
    """Kafka producer for trades."""

    def __init__(self) -> None:
        self.producer = Producer(
            {
                "bootstrap.servers": kafka_settings.bootstrap_servers,
                "message.timeout.ms": 5000,
            }
        )
        self.topic = kafka_settings.deals_topic

    def send_deal(self, deal_data: dict) -> None:
        """Send deal message to Kafka."""
        self.producer.produce(self.topic, value=json.dumps(deal_data).encode("utf-8"))
        self.producer.poll(0)
