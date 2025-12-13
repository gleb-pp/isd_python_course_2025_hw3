import logging
import traceback
from threading import Thread

from trading_bots.common.db import db
from trading_bots.common.infrastructure.kafka.deals_consumer import DealsConsumer
from trading_bots.mean_reversion_bot.services.trading import MeanReversionTradingService
from trading_bots.momentum_bot.services.trading import MomentumTradingService
from trading_bots.sma_bot.services.trading import SMATradingService

from .di import container
from .settings.bot import bot_main_settings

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
    match bot_main_settings.algorithm:
        case "Mean Reversion":
            trading_service = container.create_deal_service(MeanReversionTradingService)
        case "Momentum":
            trading_service = container.create_deal_service(MomentumTradingService)
        case _:
            trading_service = container.create_deal_service(SMATradingService)
    deals_consumer = container.create_deals_consumer(trading_service)
    deals_consumer_thread = Thread(
        target=run_consumer_with_error_handling(deals_consumer),
        name="deals_consumer",
        daemon=True,
    )
    deals_consumer_thread.start()
    logger.info("Bot started successfully")
