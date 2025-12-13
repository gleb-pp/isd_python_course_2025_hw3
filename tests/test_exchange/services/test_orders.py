from typing import cast
from unittest.mock import MagicMock

import pytest

from common.models.orders import Order, OrderID
from exchange.infrastructure.adapters.orders import OrderAdapter
from exchange.services.deals import DealService
from exchange.services.orders import OrderService


class TestOrderService:
    """Test suite for OrderService."""

    @pytest.fixture
    def mock_order_adapter(self) -> OrderAdapter:
        """Fixture for mocked OrderAdapter."""
        return cast("MagicMock", MagicMock(spec=OrderAdapter))

    @pytest.fixture
    def mock_deal_service(self) -> DealService:
        """Fixture for mocked DealService."""
        return cast("MagicMock", MagicMock(spec=DealService))

    @pytest.fixture
    def order_service(
        self, mock_order_adapter: OrderAdapter, mock_deal_service: DealService
    ) -> OrderService:
        """Fixture for OrderService."""
        return OrderService(
            order_adapter=mock_order_adapter, deal_service=mock_deal_service
        )

    @pytest.fixture
    def sample_order(self) -> Order:
        """Fixture for sample Order domain model."""
        return Order(
            ticker_name="AAPL",
            order_type="BUY",
            price=100.0,
            quantity=5,
            bot_id=1,
        )

    @pytest.fixture
    def sample_order_id(self) -> OrderID:
        """Fixture for sample OrderID."""
        return OrderID(ticker_name="AAPL", bot_id=1)

    def test_create_order(
        self,
        order_service: OrderService,
        mock_order_adapter: OrderAdapter,
        mock_deal_service: DealService,
        sample_order: Order,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        """Test creating a new order."""
        mock_order_db = MagicMock()
        cast("MagicMock", mock_order_adapter.create_order).return_value = mock_order_db

        # mock metrics
        mock_metric = MagicMock()
        monkeypatch.setattr(
            "exchange.services.orders.orders_created_total", mock_metric
        )
        monkeypatch.setattr(
            "exchange.services.orders.orders_removed_total", MagicMock()
        )

        order_service.create_order(sample_order)

        cast("MagicMock", mock_order_adapter.create_order).assert_called_once_with(
            sample_order
        )
        cast("MagicMock", mock_deal_service.search_deals).assert_called_once_with(
            mock_order_db
        )
        mock_metric.inc.assert_called_once()

    def test_remove_order(
        self,
        order_service: OrderService,
        mock_order_adapter: OrderAdapter,
        sample_order_id: OrderID,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        """Test removing an existing order."""
        mock_order_db = MagicMock()
        cast("MagicMock", mock_order_adapter.get_order).return_value = mock_order_db

        # mock metrics
        mock_metric = MagicMock()
        monkeypatch.setattr(
            "exchange.services.orders.orders_removed_total", mock_metric
        )
        monkeypatch.setattr(
            "exchange.services.orders.orders_created_total", MagicMock()
        )

        order_service.remove_order(sample_order_id)

        cast("MagicMock", mock_order_adapter.get_order).assert_called_once_with(
            sample_order_id
        )
        cast("MagicMock", mock_order_adapter.delete_order).assert_called_once_with(
            mock_order_db
        )
        mock_metric.inc.assert_called_once()
