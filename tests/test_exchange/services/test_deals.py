import logging
from datetime import UTC, datetime
from typing import cast
from unittest.mock import MagicMock

import pytest
from sqlalchemy.orm import Session

from exchange.infrastructure.adapters.deals import DealAdapter
from exchange.infrastructure.adapters.orders import OrderAdapter
from exchange.infrastructure.db_models.orders import OrderDB, OrderType
from exchange.infrastructure.kafka.deals_producer import DealsProducer
from exchange.services.deals import DealService


@pytest.fixture
def mock_deal_db() -> MagicMock:
    """Fixture for a mocked Deal DB model."""
    deal = MagicMock()
    deal.ticker_name = "AAPL"
    deal.price = 100.0
    deal.quantity = 5
    deal.seller_bot_id = 2
    deal.buyer_bot_id = 1
    deal.created_at = datetime.now(tz=UTC)
    return deal


class TestDealService:
    """Test suite for DealService."""

    @pytest.fixture
    def mock_order_adapter(self) -> OrderAdapter:
        """Fixture for mocked OrderAdapter."""
        adapter = cast("MagicMock", MagicMock(spec=OrderAdapter))
        adapter.db = cast("MagicMock", MagicMock(spec=Session))
        return adapter

    @pytest.fixture
    def mock_deal_adapter(self) -> DealAdapter:
        """Fixture for mocked DealAdapter."""
        return cast("MagicMock", MagicMock(spec=DealAdapter))

    @pytest.fixture
    def mock_deals_producer(self) -> DealsProducer:
        """Fixture for mocked DealsProducer."""
        return cast("MagicMock", MagicMock(spec=DealsProducer))

    @pytest.fixture
    def mock_logger(self) -> logging.Logger:
        """Fixture for mocked logger."""
        return cast("MagicMock", MagicMock(spec=logging.Logger))

    @pytest.fixture
    def deal_service(
        self,
        mock_order_adapter: OrderAdapter,
        mock_deals_producer: DealsProducer,
        mock_deal_adapter: DealAdapter,
        mock_logger: logging.Logger,
    ) -> DealService:
        """Fixture for DealService."""
        return DealService(
            order_adapter=mock_order_adapter,
            deals_producer=mock_deals_producer,
            deal_adapter=mock_deal_adapter,
            logger=mock_logger,
        )

    @pytest.fixture
    def buy_order(self) -> OrderDB:
        """Fixture for a sample BUY OrderDB model."""
        order = MagicMock(spec=OrderDB)
        order.order_type = OrderType.BUY
        order.price = 100.0
        order.quantity = 5
        order.bot_id = 1
        order.ticker_name = "AAPL"
        return order

    @pytest.fixture
    def sell_order(self) -> OrderDB:
        """Fixture for a sample SELL OrderDB model."""
        order = MagicMock(spec=OrderDB)
        order.order_type = OrderType.SELL
        order.price = 95.0
        order.quantity = 10
        order.bot_id = 2
        order.ticker_name = "AAPL"
        return order

    def test_initialization(
        self,
        deal_service: DealService,
        mock_order_adapter: OrderAdapter,
        mock_deal_adapter: DealAdapter,
        mock_deals_producer: DealsProducer,
    ) -> None:
        """Test DealService initialization."""
        assert deal_service.orders == mock_order_adapter
        assert deal_service.deals_producer == mock_deals_producer
        assert deal_service.deals == mock_deal_adapter

    def test_search_deals_buy_quantity_less_than_sell(
        self,
        deal_service: DealService,
        mock_order_adapter: OrderAdapter,
        mock_deal_adapter: DealAdapter,
        buy_order: OrderDB,
        sell_order: OrderDB,
        mock_deal_db: MagicMock,
    ) -> None:
        """BUY order quantity < SELL order quantity."""
        cast("MagicMock", mock_order_adapter.get_sell_orders_less_than).return_value = [
            sell_order
        ]
        cast("MagicMock", mock_deal_adapter.create_deal).return_value = mock_deal_db

        deal_service.search_deals(buy_order)

        cast("MagicMock", mock_deal_adapter.create_deal).assert_called_once()
        cast("MagicMock", mock_order_adapter.db.delete).assert_called_once_with(
            buy_order
        )

    def test_search_deals_buy_quantity_greater_than_sell(
        self,
        deal_service: DealService,
        mock_order_adapter: OrderAdapter,
        mock_deal_adapter: DealAdapter,
        buy_order: OrderDB,
        sell_order: OrderDB,
        mock_deal_db: MagicMock,
    ) -> None:
        """BUY order quantity > SELL order quantity."""
        buy_order.quantity = 15
        cast("MagicMock", mock_order_adapter.get_sell_orders_less_than).return_value = [
            sell_order
        ]
        cast("MagicMock", mock_deal_adapter.create_deal).return_value = mock_deal_db

        deal_service.search_deals(buy_order)

        cast("MagicMock", mock_deal_adapter.create_deal).assert_called_once()
        cast("MagicMock", mock_order_adapter.db.delete).assert_called_once_with(
            sell_order
        )

    def test_search_deals_buy_quantity_equal_to_sell(
        self,
        deal_service: DealService,
        mock_order_adapter: OrderAdapter,
        mock_deal_adapter: DealAdapter,
        buy_order: OrderDB,
        sell_order: OrderDB,
        mock_deal_db: MagicMock,
    ) -> None:
        """BUY order quantity == SELL order quantity."""
        sell_order.quantity = 5
        cast("MagicMock", mock_order_adapter.get_sell_orders_less_than).return_value = [
            sell_order
        ]
        cast("MagicMock", mock_deal_adapter.create_deal).return_value = mock_deal_db

        deal_service.search_deals(buy_order)

        cast("MagicMock", mock_deal_adapter.create_deal).assert_called_once()

        delete_calls = [
            call_args[0][0]
            for call_args in cast(
                "MagicMock", mock_order_adapter.db.delete
            ).call_args_list
        ]
        assert buy_order in delete_calls
        assert sell_order in delete_calls
        assert len(delete_calls) == 1 + 1

    def test_search_deals_sell_order_path(
        self,
        deal_service: DealService,
        mock_order_adapter: OrderAdapter,
        mock_deal_adapter: DealAdapter,
        buy_order: OrderDB,
        sell_order: OrderDB,
        mock_deal_db: MagicMock,
    ) -> None:
        """SELL order uses get_buy_orders_greater_than."""
        cast(
            "MagicMock", mock_order_adapter.get_buy_orders_greater_than
        ).return_value = [buy_order]
        cast("MagicMock", mock_deal_adapter.create_deal).return_value = mock_deal_db

        deal_service.search_deals(sell_order)

        cast(
            "MagicMock", mock_order_adapter.get_buy_orders_greater_than
        ).assert_called_once_with(sell_order.price)
        cast("MagicMock", mock_deal_adapter.create_deal).assert_called_once()

    def test_process_deal_creates_deal_and_sends_event(
        self,
        deal_service: DealService,
        mock_deal_adapter: DealAdapter,
        mock_deals_producer: DealsProducer,
        buy_order: OrderDB,
        sell_order: OrderDB,
        monkeypatch: pytest.MonkeyPatch,
        mock_deal_db: MagicMock,
    ) -> None:
        """Test _process_deal full flow."""
        cast("MagicMock", mock_deal_adapter.create_deal).return_value = mock_deal_db

        # mock metrics
        mock_metric = MagicMock()
        monkeypatch.setattr("exchange.services.deals.deals_total", mock_metric)
        monkeypatch.setattr("exchange.services.deals.deals_volume_total", mock_metric)
        monkeypatch.setattr("exchange.services.deals.deals_turnover_total", mock_metric)

        deal_service._process_deal(
            seller_order=sell_order, buyer_order=buy_order, price=100.0, quantity=3
        )

        cast("MagicMock", mock_deal_adapter.create_deal).assert_called_once()
        cast("MagicMock", mock_deals_producer.send_deal).assert_called_once()
