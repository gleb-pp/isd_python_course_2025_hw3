from typing import Any
from unittest.mock import MagicMock, create_autospec

import pytest
from sqlalchemy.orm import Session

import exchange.domain.exceptions.orders as order_errors
from common.models.orders import Order, OrderID
from exchange.infrastructure.adapters.orders import OrderAdapter
from exchange.infrastructure.db_models.orders import OrderDB, OrderType


class TestOrderAdapter:
    """Test suite for OrderAdapter."""

    @pytest.fixture
    def mock_session(self) -> Session:
        """Fixture for mocked SQLAlchemy session."""
        return create_autospec(Session, instance=True)

    @pytest.fixture
    def order_adapter(self, mock_session: Session) -> OrderAdapter:
        """Fixture for OrderAdapter with mocked session."""
        return OrderAdapter(mock_session)

    @pytest.fixture
    def sample_order_data(self) -> dict[str, Any]:
        """Fixture for sample order data."""
        return {
            "ticker_name": "AAPL",
            "order_type": "BUY",
            "price": 150.0,
            "quantity": 10,
            "bot_id": 1,
        }

    @pytest.fixture
    def sample_order_model(self, sample_order_data: dict[str, Any]) -> Order:
        """Fixture for sample Order domain model."""
        return Order(**sample_order_data)

    @pytest.fixture
    def sample_order_id(self) -> OrderID:
        """Fixture for sample OrderID."""
        return OrderID(ticker_name="AAPL", bot_id=1)

    def test_initialization(self, mock_session: Session) -> None:
        """Test OrderAdapter initialization."""
        adapter = OrderAdapter(mock_session)

        assert adapter.db == mock_session
        assert isinstance(adapter.db, Session)

    @pytest.mark.parametrize(
        ("order_type", "expected_db_type"),
        [
            ("BUY", OrderType.BUY),
            ("SELL", OrderType.SELL),
        ],
    )
    def test_create_order_with_different_order_types(
        self,
        order_adapter: OrderAdapter,
        mock_session: Session,
        sample_order_data: dict[str, Any],
        order_type: str,
        expected_db_type: OrderType,
    ) -> None:
        """Test order creation for BUY and SELL types."""
        sample_order_data["order_type"] = order_type
        order_model = Order(**sample_order_data)

        mock_session.add = MagicMock()
        mock_session.flush = MagicMock()

        result = order_adapter.create_order(order_model)

        mock_session.add.assert_called_once()
        mock_session.flush.assert_called_once()

        added_order = mock_session.add.call_args[0][0]

        assert isinstance(added_order, OrderDB)
        assert added_order.ticker_name == order_model.ticker_name
        assert added_order.order_type == expected_db_type
        assert added_order.price == order_model.price
        assert added_order.quantity == order_model.quantity
        assert added_order.bot_id == order_model.bot_id
        assert result == added_order

    def test_create_order_handles_database_exception(
        self,
        order_adapter: OrderAdapter,
        mock_session: Session,
        sample_order_model: Order,
    ) -> None:
        """Test exception handling during order creation."""
        mock_session.add = MagicMock()
        mock_session.flush = MagicMock(side_effect=Exception("DB error"))

        with pytest.raises(Exception, match="DB error"):
            order_adapter.create_order(sample_order_model)

        mock_session.add.assert_called_once()

    def test_get_order_success(
        self,
        order_adapter: OrderAdapter,
        mock_session: Session,
        sample_order_id: OrderID,
    ) -> None:
        """Test successful order retrieval."""
        mock_order = MagicMock(spec=OrderDB)

        query_mock = MagicMock()
        filter_mock = MagicMock()

        mock_session.query.return_value = query_mock
        query_mock.filter.return_value = filter_mock
        filter_mock.first.return_value = mock_order

        result = order_adapter.get_order(sample_order_id)

        mock_session.query.assert_called_once_with(OrderDB)
        assert result == mock_order

    def test_get_order_not_found(
        self,
        order_adapter: OrderAdapter,
        mock_session: Session,
        sample_order_id: OrderID,
    ) -> None:
        """Test OrderNotFoundError when order does not exist."""
        query_mock = MagicMock()
        filter_mock = MagicMock()

        mock_session.query.return_value = query_mock
        query_mock.filter.return_value = filter_mock
        filter_mock.first.return_value = None

        with pytest.raises(order_errors.OrderNotFoundError):
            order_adapter.get_order(sample_order_id)

    def test_get_sell_orders_less_than(
        self,
        order_adapter: OrderAdapter,
        mock_session: Session,
    ) -> None:
        """Test retrieving sell orders with price less than or equal to given value."""
        mock_orders: list[OrderDB] = [MagicMock(spec=OrderDB)]

        query_mock = MagicMock()
        filter_mock = MagicMock()
        order_by_mock = MagicMock()

        mock_session.query.return_value = query_mock
        query_mock.filter.return_value = filter_mock
        filter_mock.order_by.return_value = order_by_mock
        order_by_mock.all.return_value = mock_orders

        result = order_adapter.get_sell_orders_less_than(100.0)

        mock_session.query.assert_called_once_with(OrderDB)
        assert result == mock_orders

    def test_get_buy_orders_greater_than(
        self,
        order_adapter: OrderAdapter,
        mock_session: Session,
    ) -> None:
        """Test retrieving buy orders with price greater than the given value."""
        mock_orders: list[OrderDB] = [MagicMock(spec=OrderDB)]

        query_mock = MagicMock()
        filter_mock = MagicMock()
        order_by_mock = MagicMock()

        mock_session.query.return_value = query_mock
        query_mock.filter.return_value = filter_mock
        filter_mock.order_by.return_value = order_by_mock
        order_by_mock.all.return_value = mock_orders

        result = order_adapter.get_buy_orders_greater_than(200.0)

        mock_session.query.assert_called_once_with(OrderDB)
        assert result == mock_orders

    def test_delete_order(
        self,
        order_adapter: OrderAdapter,
        mock_session: Session,
    ) -> None:
        """Test order deletion."""
        mock_order = MagicMock(spec=OrderDB)
        mock_session.delete = MagicMock()

        order_adapter.delete_order(mock_order)

        mock_session.delete.assert_called_once_with(mock_order)
