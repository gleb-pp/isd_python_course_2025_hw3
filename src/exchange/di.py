from confluent_kafka import Consumer, Producer
from sqlalchemy.orm import Session

from common.settings.kafka import kafka_settings
from exchange.infrastructure.adapters.deals import DealAdapter
from exchange.infrastructure.adapters.orders import OrderAdapter
from exchange.infrastructure.adapters.tickers import TickerAdapter
from exchange.infrastructure.kafka.deals_producer import DealsProducer
from exchange.infrastructure.kafka.order_consumer import OrderConsumer
from exchange.services.deals import DealService
from exchange.services.order_processor import OrderProcessor
from exchange.services.orders import OrderService
from exchange.services.tickers import TickerService


class Container:
    """Container class for managing the dependencies."""

    def create_ticker_service(self, db: Session) -> TickerService:
        """Create an instance of TickerService with its dependencies."""
        ticker_adapter = TickerAdapter(db)
        return TickerService(db=db, ticker_adapter=ticker_adapter)

    def create_kafka_producer(self) -> Producer:
        """Create an instance of Kafka Producer."""
        return Producer(
            {
                "bootstrap.servers": kafka_settings.bootstrap_servers,
                "message.timeout.ms": 5000,
            }
        )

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

    def create_order_adapter(self, db: Session) -> OrderAdapter:
        """Create an instance of OrderAdapter."""
        return OrderAdapter(db)

    def create_deal_service(
        self,
        order_adapter: OrderAdapter,
        deals_producer: DealsProducer,
    ) -> DealService:
        """Create an instance of DealService with its dependencies."""
        return DealService(
            order_adapter=order_adapter,
            deals_producer=deals_producer,
            deal_adapter=DealAdapter(order_adapter.db),
        )

    def create_order_service(
        self, db_conn: Session, deals_producer: DealsProducer
    ) -> OrderService:
        """Create an instance of OrderService with its dependencies."""
        order_adapter = self.create_order_adapter(db_conn)
        deal_service = self.create_deal_service(
            order_adapter=order_adapter,
            deals_producer=deals_producer,
        )
        return OrderService(
            order_adapter=order_adapter,
            deal_service=deal_service,
        )

    def create_deals_producer(self) -> DealsProducer:
        """Create an instance of DealsProducer with its dependencies."""
        return DealsProducer(kafka_producer=self.create_kafka_producer())

    def create_order_processor(self) -> OrderProcessor:
        """Create an instance of OrderProcessor with its dependencies."""
        return OrderProcessor(
            deals_producer=self.create_deals_producer(),
            create_order_service=self.create_order_service,
        )

    def create_order_consumer(self) -> OrderConsumer:
        """Create an instance of OrderConsumer with its dependencies."""
        return OrderConsumer(
            order_processor=self.create_order_processor(),
            kafka_consumer=self.create_kafka_consumer(),
        )


container = Container()
