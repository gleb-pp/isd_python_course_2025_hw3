from threading import Thread

from exchange.infrastructure.kafka.order_consumer import OrderConsumer


def start_kafka() -> None:
    """Launch kafka producer and consumer."""
    consumer = OrderConsumer()
    consumer_thread = Thread(
        target=consumer.start_consuming, name="kafka_consumer", daemon=True
    )
    consumer_thread.start()
