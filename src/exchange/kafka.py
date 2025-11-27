from exchange.infrastructure.kafka.consumer import OrderConsumer
from exchange.infrastructure.kafka.producer import TradeProducer
from threading import Thread

def start_kafka():
    producer = TradeProducer()
    consumer = OrderConsumer(trade_producer=producer)
    consumer_thread = Thread(
        target=consumer.start_consuming,
        name="kafka_consumer",
        daemon=True
    )
    consumer_thread.start()
