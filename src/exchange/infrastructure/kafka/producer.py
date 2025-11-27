from confluent_kafka import Producer
import json
from exchange.settings.kafka import kafka_settings


class TradeProducer:
    def __init__(self):
        self.producer = Producer({
            "bootstrap.servers": kafka_settings.bootstrap_servers,
            "message.timeout.ms": 5000
        })
        self.trades_topic = kafka_settings.trades_topic
    
    def send_trade(self, trade_data: dict):
        """Send trade message to Kafka."""
        try:
            self.producer.produce(
                self.trades_topic,
                value=json.dumps(trade_data).encode('utf-8')
            )
            self.producer.poll(0)
        except Exception as e:
            print(f"Failed to send trade: {e}")
    
    def flush(self):
        """Wait for all messages to be delivered."""
        self.producer.flush()
