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
        self.trades_topic = kafka_settings.trades_topic
        self.orders_responce_topic = kafka_settings.orders_responce_topic

    def send_trade(self, trade_data: dict) -> None:
        """Send trade message to Kafka."""
        self.producer.produce(
            self.trades_topic, value=json.dumps(trade_data).encode("utf-8")
        )
        self.producer.poll(0)

    def send_responce(self, responce_data: dict) -> None:
        """Send responce message to Kafka."""
        self.producer.produce(
            self.orders_responce_topic, value=json.dumps(responce_data).encode("utf-8")
        )
        self.producer.poll(0)

    def flush(self) -> None:
        """Wait for all messages to be delivered."""
        self.producer.flush()
