import logging
import traceback
from random import randint
from threading import Thread

from trading_bots.common.db import db
from trading_bots.common.infrastructure.kafka.deals_consumer import DealsConsumer
from trading_bots.common.infrastructure.kafka.order_producer import OrderProducer
from trading_bots.sma_bot.services.trading import SMATradingService

# from trading_bots.mean_reversion_bot.services.trading import MeanReversionTradingService
# from trading_bots.momentum_bot.services.trading import MomentumTradingService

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
    logger.info("Starting Bot...")
    db.create_tables()
    order_producer = OrderProducer()
    # match bot_mode_settings.algorithm:
    #     case "Mean Reversion":
    #         trading_service = MeanReversionTradingService(
    #             int(randint(1, 10000)),
    #             order_producer
    #         )
    #     case "Momentum":
    #         trading_service = MomentumTradingService(
    #             int(randint(1, 10000)),
    #             order_producer
    #         )
    #     case _:
    #         trading_service = SMATradingService(
    #             int(randint(1, 10000)),
    #             order_producer
    #         )
    trading_service = SMATradingService(int(randint(1, 10000)), order_producer)
    deals_consumer = DealsConsumer(trading_service)
    deals_consumer_thread = Thread(
        target=run_consumer_with_error_handling(deals_consumer),
        name="deals_consumer",
        daemon=True,
    )
    deals_consumer_thread.start()
    logger.info("Bot started successfully")
