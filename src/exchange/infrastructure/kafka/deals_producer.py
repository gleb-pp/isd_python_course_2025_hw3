import json

from confluent_kafka import Producer

from common.settings.kafka import kafka_settings


class DealsProducer:
    """Kafka producer for trades."""

    def __init__(
        self,
        kafka_producer: Producer,
    ) -> None:
        self.kafka_producer = kafka_producer
        self.topic = kafka_settings.deals_topic

    def send_deal(self, deal_data: dict) -> None:
        """Send deal message to Kafka."""
        if "created_at" in deal_data and hasattr(deal_data["created_at"], "isoformat"):
            deal_data["created_at"] = deal_data["created_at"].isoformat()
        self.kafka_producer.produce(
            self.topic, value=json.dumps(deal_data).encode("utf-8")
        )
        self.kafka_producer.poll(0)
