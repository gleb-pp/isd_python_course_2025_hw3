from threading import Thread
from uuid import uuid4

from sma_bot.db import db
from sma_bot.infrastructure.kafka.deals_consumer import DealsConsumer
from sma_bot.infrastructure.kafka.response_consumer import ResponseConsumer
from sma_bot.services.trading import TradingService

db.create_tables()
bot_id = int(uuid4())

trading_service = TradingService()
trading_service_thread = Thread(
    target=trading_service.start_trading, name="trading_service", daemon=True
)
trading_service_thread.start()

responce_consumer = ResponseConsumer(bot_id)
responce_consumer_thread = Thread(
    target=responce_consumer.start_consuming, name="response_consumer", daemon=True
)
responce_consumer_thread.start()

deals_consumer = DealsConsumer(bot_id)
deals_consumer_thread = Thread(
    target=deals_consumer.start_consuming, name="deals_consumer", daemon=True
)
deals_consumer_thread.start()
