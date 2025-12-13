from typing import Any, cast
from unittest.mock import MagicMock, create_autospec

import pytest
from sqlalchemy.orm import Session

import exchange.domain.exceptions.tickers as ticker_errors
from common.models.tickers import TickerBase
from exchange.infrastructure.adapters.tickers import TickerAdapter
from exchange.infrastructure.db_models.tickers import TickerDB


class TestTickerAdapter:
    """Test suite for TickerAdapter."""

    @pytest.fixture
    def mock_session(self) -> Session:
        """Fixture for mocked SQLAlchemy session."""
        return create_autospec(Session, instance=True)

    @pytest.fixture
    def ticker_adapter(self, mock_session: Session) -> TickerAdapter:
        """Fixture for TickerAdapter with mocked session."""
        return TickerAdapter(mock_session)

    @pytest.fixture
    def sample_ticker_data(self) -> dict[str, Any]:
        """Fixture for sample ticker data."""
        return {
            "name": "AAPL",
            "base_price": 150.0,
            "current_price": 155.0,
            "emittent": "Apple Inc.",
        }

    @pytest.fixture
    def sample_ticker_base(self, sample_ticker_data: dict[str, Any]) -> TickerBase:
        """Fixture for TickerBase domain model."""
        return TickerBase(**sample_ticker_data)

    def test_initialization(self, mock_session: Session) -> None:
        """Test TickerAdapter initialization."""
        adapter = TickerAdapter(mock_session)
        assert adapter.db == mock_session
        assert isinstance(adapter.db, Session)

    def test_create_ticker_success(
        self,
        ticker_adapter: TickerAdapter,
        mock_session: Session,
        sample_ticker_base: TickerBase,
    ) -> None:
        """Test successful ticker creation."""
        query_mock = MagicMock()
        cast("MagicMock", mock_session.query).return_value = query_mock
        cast("MagicMock", query_mock.scalar).return_value = False

        add_mock = cast("MagicMock", mock_session.add)
        flush_mock = cast("MagicMock", mock_session.flush)

        result = ticker_adapter.create_ticker(sample_ticker_base)

        add_mock.assert_called_once()
        flush_mock.assert_called_once()

        added_ticker = add_mock.call_args[0][0]
        assert isinstance(added_ticker, TickerDB)
        assert added_ticker.name == sample_ticker_base.name
        assert added_ticker.base_price == sample_ticker_base.base_price
        assert added_ticker.current_price == sample_ticker_base.current_price
        assert added_ticker.emittent == sample_ticker_base.emittent
        assert result == added_ticker

    def test_create_ticker_when_ticker_already_exists(
        self,
        ticker_adapter: TickerAdapter,
        mock_session: Session,
        sample_ticker_base: TickerBase,
    ) -> None:
        """Test ticker creation when ticker already exists."""
        query_mock = MagicMock()
        cast("MagicMock", mock_session.query).return_value = query_mock
        cast("MagicMock", query_mock.scalar).return_value = True

        with pytest.raises(
            ticker_errors.TickerExistsError,
            match=sample_ticker_base.name,
        ):
            ticker_adapter.create_ticker(sample_ticker_base)

    def test_get_ticker_success(
        self,
        ticker_adapter: TickerAdapter,
        mock_session: Session,
    ) -> None:
        """Test successful retrieval of a ticker."""
        mock_ticker = MagicMock(spec=TickerDB)
        query_mock = MagicMock()
        filter_mock = MagicMock()

        cast("MagicMock", mock_session.query).return_value = query_mock
        cast("MagicMock", query_mock.filter).return_value = filter_mock
        cast("MagicMock", filter_mock.first).return_value = mock_ticker

        result = ticker_adapter.get_ticker("AAPL")

        cast("MagicMock", mock_session.query).assert_called_once_with(TickerDB)
        assert result == mock_ticker

    def test_get_ticker_not_found(
        self,
        ticker_adapter: TickerAdapter,
        mock_session: Session,
    ) -> None:
        """Test retrieval of a non-existent ticker."""
        query_mock = MagicMock()
        filter_mock = MagicMock()

        cast("MagicMock", mock_session.query).return_value = query_mock
        cast("MagicMock", query_mock.filter).return_value = filter_mock
        cast("MagicMock", filter_mock.first).return_value = None

        with pytest.raises(ticker_errors.TickerNotFoundError, match="AAPL"):
            ticker_adapter.get_ticker("AAPL")

    def test_delete_ticker(
        self,
        ticker_adapter: TickerAdapter,
        mock_session: Session,
    ) -> None:
        """Test deletion of a ticker."""
        mock_ticker = MagicMock(spec=TickerDB)
        delete_mock = cast("MagicMock", mock_session.delete)

        ticker_adapter.delete_ticker(mock_ticker)

        delete_mock.assert_called_once_with(mock_ticker)

    def test_get_active_tickers(
        self,
        ticker_adapter: TickerAdapter,
        mock_session: Session,
    ) -> None:
        """Test retrieval of all active tickers."""
        mock_tickers = [MagicMock(spec=TickerDB)]
        query_mock = MagicMock()
        cast("MagicMock", mock_session.query).return_value = query_mock
        cast("MagicMock", query_mock.all).return_value = mock_tickers

        result = ticker_adapter.get_active_tickers()

        cast("MagicMock", mock_session.query).assert_called_once_with(TickerDB)
        assert result == mock_tickers

    def test_assert_event_not_exits_when_not_exists(
        self,
        ticker_adapter: TickerAdapter,
        mock_session: Session,
    ) -> None:
        """Test _assert_event_not_exits when ticker does not exist."""
        query_mock = MagicMock()
        cast("MagicMock", mock_session.query).return_value = query_mock
        cast("MagicMock", query_mock.scalar).return_value = False

        ticker_adapter._assert_event_not_exits("AAPL")

    def test_assert_event_not_exits_when_exists(
        self,
        ticker_adapter: TickerAdapter,
        mock_session: Session,
    ) -> None:
        """Test _assert_event_not_exits when ticker exists."""
        query_mock = MagicMock()
        cast("MagicMock", mock_session.query).return_value = query_mock
        cast("MagicMock", query_mock.scalar).return_value = True

        with pytest.raises(ticker_errors.TickerExistsError, match="AAPL"):
            ticker_adapter._assert_event_not_exits("AAPL")
