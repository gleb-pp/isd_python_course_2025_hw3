import logging
from threading import Thread
from uuid import uuid4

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


if __name__ == "__main__":
    logger.info("Starting SMA Bot...")
    db.create_tables()
    order_producer = OrderProducer()
    trading_service = TradingService(int(uuid4()), order_producer)
    deals_consumer = DealsConsumer(trading_service)
    deals_consumer_thread = Thread(
        target=deals_consumer.start_consuming, name="deals_consumer", daemon=True
    )
    deals_consumer_thread.start()
    logger.info("SMA Bot started successfully")
