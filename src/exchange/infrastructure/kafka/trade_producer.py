import json

from confluent_kafka import Producer

from exchange.settings.kafka import kafka_settings


class TradeProducer:
    """Kafka producer for trades."""

    def __init__(self) -> None:
        self.producer = Producer(
            {
                "bootstrap.servers": kafka_settings.bootstrap_servers,
                "message.timeout.ms": 5000,
            }
        )
        self.topic = kafka_settings.trades_topic

    def send_trade(self, trade_data: dict) -> None:
        """Send trade message to Kafka."""
        self.producer.produce(
            self.topic, value=json.dumps(trade_data).encode("utf-8")
        )
        self.producer.poll(0)
