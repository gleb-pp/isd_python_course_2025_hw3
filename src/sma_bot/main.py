from threading import Thread

from sma_bot.db import db
from sma_bot.infrastructure.kafka.deals_consumer import DealsConsumer
from sma_bot.infrastructure.kafka.order_producer import OrderProducer
from sma_bot.services.trading import TradingService

db.create_tables()

order_producer = OrderProducer()
trading_service = TradingService(order_producer)
deals_consumer = DealsConsumer(trading_service)
deals_consumer_thread = Thread(
    target=deals_consumer.start_consuming, name="deals_consumer", daemon=True
)
deals_consumer_thread.start()
