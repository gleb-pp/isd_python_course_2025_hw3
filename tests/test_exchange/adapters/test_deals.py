from typing import Any, cast
from unittest.mock import MagicMock, create_autospec

import pytest
from sqlalchemy.orm import Session

from common.models.deals import Deal
from exchange.infrastructure.adapters.deals import DealAdapter


class TestDealAdapter:
    """Test suite for DealAdapter."""

    @pytest.fixture
    def mock_session(self) -> Session:
        """Fixture for mocked SQLAlchemy session."""
        return create_autospec(Session, instance=True)

    @pytest.fixture
    def deal_adapter(self, mock_session: Session) -> DealAdapter:
        """Fixture for DealAdapter with mocked session."""
        return DealAdapter(mock_session)

    @pytest.fixture
    def sample_deal_data(self) -> dict[str, Any]:
        """Fixture for sample deal data."""
        return {
            "ticker_name": "AAPL",
            "price": 150.50,
            "quantity": 10,
            "seller_bot_id": 1,
            "buyer_bot_id": 2,
        }

    @pytest.fixture
    def sample_deal_model(self, sample_deal_data: dict[str, Any]) -> Deal:
        """Fixture for sample deal model."""
        return Deal(**sample_deal_data)

    def test_initialization(self, mock_session: Session) -> None:
        """Test DealAdapter initialization."""
        adapter = DealAdapter(mock_session)

        assert adapter.db == mock_session
        assert isinstance(adapter.db, Session)

    def test_create_deal_handles_database_exception(
        self, deal_adapter: DealAdapter, mock_session: Session, sample_deal_model: Deal
    ) -> None:
        """Test exception handling during database operations."""
        mock_session_add = cast("MagicMock", mock_session.add)
        mock_session_flush = cast("MagicMock", mock_session.flush)

        mock_session_flush.side_effect = Exception("Database connection error")

        with pytest.raises(Exception, match="Database connection error"):
            deal_adapter.create_deal(sample_deal_model)

        mock_session_add.assert_called_once()

    @pytest.mark.parametrize(
        ("field", "value", "expected_ticker"),
        [
            ("ticker_name", "MSFT", "MSFT"),
            ("price", 350.25, "AAPL"),
            ("quantity", 15, "AAPL"),
            ("seller_bot_id", 10, "AAPL"),
            ("buyer_bot_id", 20, "AAPL"),
        ],
    )
    def test_create_deal_with_various_field_values(
        self,
        deal_adapter: DealAdapter,
        mock_session: Session,
        sample_deal_data: dict[str, Any],
        field: str,
        value: object,
        expected_ticker: str,
    ) -> None:
        """Parametrized test for different field values in deal creation."""
        modified_data = sample_deal_data.copy()
        modified_data[field] = value

        deal_model = Deal(**modified_data)

        # Используем cast для моков
        mock_session_add = cast("MagicMock", mock_session.add)
        mock_session_flush = cast("MagicMock", mock_session.flush)

        # Сбрасываем вызовы, чтобы не было конфликтов
        mock_session_add.reset_mock()
        mock_session_flush.reset_mock()

        result = deal_adapter.create_deal(deal_model)

        mock_session_add.assert_called_once()
        call_arg = mock_session_add.call_args[0][0]

        assert getattr(call_arg, field) == value
        assert call_arg.ticker_name == expected_ticker

        for key in modified_data:
            if key != field:
                assert getattr(call_arg, key) == modified_data[key]

        assert result == call_arg
        assert getattr(result, field) == value
        assert result.ticker_name == expected_ticker
