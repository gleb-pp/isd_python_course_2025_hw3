import logging
import traceback
from random import randint
from threading import Thread

from sma_bot.db import db
from sma_bot.infrastructure.kafka.deals_consumer import DealsConsumer
from sma_bot.infrastructure.kafka.order_producer import OrderProducer
from sma_bot.services.trading import TradingService

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[logging.StreamHandler()],
)

logger = logging.getLogger(__name__)


def run_consumer_with_error_handling(consumer: DealsConsumer) -> None:
    """Launch consumer with errors."""
    try:
        consumer.start_consuming()
    except Exception:
        logger.exception("Consumer crashed")
        logger.exception(traceback.format_exc())


if __name__ == "__main__":
    logger.info("Starting SMA Bot...")
    db.create_tables()
    order_producer = OrderProducer()
    trading_service = TradingService(int(randint(1, 10000)), order_producer)
    deals_consumer = DealsConsumer(trading_service)
    deals_consumer_thread = Thread(
        target=run_consumer_with_error_handling(deals_consumer),
        name="deals_consumer",
        daemon=True,
    )
    deals_consumer_thread.start()
    logger.info("SMA Bot started successfully")
