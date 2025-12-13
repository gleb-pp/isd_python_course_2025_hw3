from unittest.mock import MagicMock, create_autospec

import pytest
from sqlalchemy.orm import Session

from common.models.orders import Order
from trading_bots.common.infrastructure.adapters.orders import OrderAdapter
from trading_bots.common.infrastructure.db_models.orders import OrderDB, OrderType


class TestOrderAdapter:
    """Test suite for OrderAdapter."""

    @pytest.fixture
    def mock_session(self) -> Session:
        """Mock SQLAlchemy session."""
        return create_autospec(Session, instance=True)

    @pytest.fixture
    def order_adapter(self, mock_session: Session) -> OrderAdapter:
        """Return OrderAdapter instance with mocked session."""
        return OrderAdapter(mock_session)

    @pytest.fixture
    def sample_order(self) -> Order:
        """Return a sample Order."""
        return Order(
            ticker_name="AAPL",
            order_type="BUY",
            price=100.0,
            quantity=5,
            bot_id=1,
        )

    @pytest.fixture
    def sample_order_db(self) -> MagicMock:
        """Return a sample OrderDB."""
        order_db = MagicMock(spec=OrderDB)
        order_db.ticker_name = "AAPL"
        order_db.order_type = OrderType.BUY
        order_db.price = 100.0
        order_db.quantity = 5
        return order_db

    def test_create_order(
        self, order_adapter: OrderAdapter, mock_session: Session, sample_order: Order
    ) -> None:
        """Test creating a new order."""
        mock_session.add = MagicMock()

        order_adapter.create_order(sample_order)

        mock_session.add.assert_called_once()
        added_order = mock_session.add.call_args[0][0]
        assert isinstance(added_order, OrderDB)
        assert added_order.ticker_name == sample_order.ticker_name
        assert added_order.order_type == OrderType.BUY
        assert added_order.price == sample_order.price
        assert added_order.quantity == sample_order.quantity

    def test_get_order(
        self,
        order_adapter: OrderAdapter,
        mock_session: Session,
        sample_order_db: MagicMock,
    ) -> None:
        """Test getting an order by ticker name."""
        query_mock = MagicMock()
        filter_mock = MagicMock()
        mock_session.query.return_value = query_mock
        query_mock.filter.return_value = filter_mock
        filter_mock.first.return_value = sample_order_db

        result = order_adapter.get_order("AAPL")

        mock_session.query.assert_called_once_with(OrderDB)
        query_mock.filter.assert_called_once()
        filter_mock.first.assert_called_once()
        assert result == sample_order_db

    def test_delete_order(
        self,
        order_adapter: OrderAdapter,
        mock_session: Session,
        sample_order_db: MagicMock,
    ) -> None:
        """Test deleting an order."""
        mock_session.delete = MagicMock()

        order_adapter.delete_order(sample_order_db)

        mock_session.delete.assert_called_once_with(sample_order_db)
