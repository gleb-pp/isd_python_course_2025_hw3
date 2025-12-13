from unittest.mock import MagicMock, patch

import pytest
from sqlalchemy.orm import Session

from common.models.orders import Position
from trading_bots.common.infrastructure.db_models.orders import OrderType
from trading_bots.common.services.order import OrderService


class TestOrderService:
    """Unit tests for OrderService."""

    @pytest.fixture
    def mock_logger(self) -> MagicMock:
        """Mock logger."""
        return MagicMock()

    @pytest.fixture
    def mock_order_producer(self) -> MagicMock:
        """Mock order producer."""
        return MagicMock()

    @pytest.fixture
    def order_service(
        self,
        mock_order_producer: MagicMock,
        mock_logger: MagicMock,
    ) -> OrderService:
        """OrderService instance with mocked dependencies."""
        return OrderService(
            bot_id=1, order_producer=mock_order_producer, logger=mock_logger
        )

    @pytest.fixture
    def mock_db(self) -> MagicMock:
        """Mock database session."""
        return MagicMock(spec=Session)

    @patch("trading_bots.common.services.order.OrderAdapter")
    def test_create_order_success(
        self,
        mock_order_adapter: MagicMock,
        order_service: OrderService,
        mock_db: MagicMock,
        mock_logger: MagicMock,
        mock_order_producer: MagicMock,
    ) -> None:
        """Successful order creation should call adapter, producer, and log."""
        position = Position(quantity=5, price=100.0)
        mock_adapter_instance = MagicMock()
        mock_order_adapter.return_value = mock_adapter_instance

        order_service.create_order("AAPL", position, OrderType.BUY, mock_db)

        mock_order_adapter.assert_called_once_with(mock_db)
        mock_adapter_instance.create_order.assert_called_once()
        mock_order_producer.send_create_order.assert_called_once()
        mock_logger.info.assert_called_once()

    @patch("trading_bots.common.services.order.OrderAdapter")
    def test_remove_order_not_found(
        self,
        mock_order_adapter: MagicMock,
        order_service: OrderService,
        mock_db: MagicMock,
        mock_order_producer: MagicMock,
        mock_logger: MagicMock,
    ) -> None:
        """If order is not found, nothing should happen."""
        mock_adapter_instance = MagicMock()
        mock_adapter_instance.get_order.return_value = None
        mock_order_adapter.return_value = mock_adapter_instance

        order_service.remove_order("AAPL", mock_db)

        mock_adapter_instance.delete_order.assert_not_called()
        mock_order_producer.send_remove_order.assert_not_called()
        mock_logger.info.assert_not_called()

    @patch("trading_bots.common.services.order.OrderAdapter")
    def test_remove_order_success(
        self,
        mock_order_adapter: MagicMock,
        order_service: OrderService,
        mock_db: MagicMock,
        mock_order_producer: MagicMock,
        mock_logger: MagicMock,
    ) -> None:
        """Successfully remove an existing order."""
        mock_adapter_instance = MagicMock()
        order_db = MagicMock()
        order_db.ticker_name = "AAPL"
        order_db.quantity = 5
        order_db.price = 100.0
        order_db.order_type.value = "BUY"

        mock_adapter_instance.get_order.return_value = order_db
        mock_order_adapter.return_value = mock_adapter_instance

        order_service.remove_order("AAPL", mock_db)

        mock_order_adapter.assert_called_once_with(mock_db)
        mock_order_producer.send_remove_order.assert_called_once()
        mock_adapter_instance.delete_order.assert_called_once_with(order_db)
        mock_logger.info.assert_called_once()
