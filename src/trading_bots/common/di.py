from random import randint

from confluent_kafka import Consumer, Producer

from common.settings.kafka import kafka_settings
from trading_bots.common.infrastructure.adapters.price import PriceAdapter
from trading_bots.common.infrastructure.kafka.deals_consumer import DealsConsumer
from trading_bots.common.infrastructure.kafka.order_producer import OrderProducer
from trading_bots.common.services.deal_processor import DealProcessor
from trading_bots.common.services.manager import DealService
from trading_bots.common.services.order import OrderService
from trading_bots.common.services.portfolio import PortfolioService
from trading_bots.common.services.trading import TradingService


class Container:
    """Container class for managing the dependencies."""

    def create_kafka_consumer(self) -> Consumer:
        """Create an instance of Kafka Consumer."""
        return Consumer(
            {
                "bootstrap.servers": kafka_settings.bootstrap_servers,
                "group.id": "stock-exchange",
                "auto.offset.reset": "earliest",
                "enable.auto.commit": False,
            }
        )

    def create_kafka_producer(self) -> Producer:
        """Create an instance of Kafka Producer."""
        return Producer(
            {
                "bootstrap.servers": kafka_settings.bootstrap_servers,
                "message.timeout.ms": 5000,
            }
        )

    def create_order_producer(self) -> OrderProducer:
        """Create an instance of OrderProducer."""
        return OrderProducer(producer=self.create_kafka_producer())

    def create_order_service(self) -> OrderService:
        """Create an instance of OrderService."""
        return OrderService(
            bot_id=int(randint(1, 10000)), order_producer=self.create_order_producer()
        )

    def create_trading_service(
        self,
        trading_service_class: type[TradingService],
        portfolio_service: PortfolioService,
    ) -> TradingService:
        """Create an instance of TradingService."""
        return trading_service_class(portfolio_service)

    def create_portfolio_service(self) -> PortfolioService:
        """Create an instance of PortfolioService."""
        return PortfolioService(
            order_service=self.create_order_service(),
            price_adapter=self.create_price_adapter(),
        )

    def create_deal_service(
        self,
        trading_service_class: type[TradingService],
    ) -> DealService:
        """Create an instance of DealService with its dependencies."""
        portfolio_service = self.create_portfolio_service()
        return DealService(
            portfolio_service=portfolio_service,
            trading_service=self.create_trading_service(
                trading_service_class=trading_service_class,
                portfolio_service=portfolio_service,
            ),
        )

    def create_deal_processor(self, trading_service: DealService) -> DealProcessor:
        """Create an instance of DealProcessor."""
        return DealProcessor(trading_service=trading_service)

    def create_deals_consumer(self, trading_service: DealService) -> DealsConsumer:
        """Create an instance of DealsConsumer with its dependencies."""
        return DealsConsumer(
            deal_processor=self.create_deal_processor(trading_service),
            consumer=self.create_kafka_consumer(),
        )

    def create_price_adapter(self) -> PriceAdapter:
        """Create an instance of PriceAdapter."""
        return PriceAdapter()


container = Container()
