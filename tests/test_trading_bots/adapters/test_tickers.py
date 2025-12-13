from typing import cast
from unittest.mock import MagicMock, create_autospec

import pytest
from sqlalchemy.orm import Session

from trading_bots.common.infrastructure.adapters.tickers import TickerAdapter
from trading_bots.common.infrastructure.db_models.tickers import TickerDB


class TestTickerAdapter:
    """Test suite for TickerAdapter."""

    @pytest.fixture
    def mock_session(self) -> Session:
        """Mock SQLAlchemy session."""
        return create_autospec(Session, instance=True)

    @pytest.fixture
    def ticker_adapter(self, mock_session: Session) -> TickerAdapter:
        """Return TickerAdapter instance with mocked session."""
        return TickerAdapter(mock_session)

    @pytest.fixture
    def sample_ticker_db(self) -> MagicMock:
        """Return a sample TickerDB."""
        ticker = MagicMock(spec=TickerDB)
        ticker.ticker_name = "AAPL"
        ticker.quantity = 10
        return ticker

    def test_get_ticker_existing(
        self,
        ticker_adapter: TickerAdapter,
        mock_session: Session,
        sample_ticker_db: MagicMock,
    ) -> None:
        """Test retrieving an existing ticker."""
        query_mock = MagicMock()
        filter_mock = MagicMock()
        cast("MagicMock", mock_session.query).return_value = query_mock
        cast("MagicMock", query_mock.filter).return_value = filter_mock
        cast("MagicMock", filter_mock.first).return_value = sample_ticker_db

        result = ticker_adapter.get_ticker("AAPL")

        cast("MagicMock", mock_session.query).assert_called_once_with(TickerDB)
        cast("MagicMock", query_mock.filter).assert_called_once()
        cast("MagicMock", filter_mock.first).assert_called_once()
        assert result == sample_ticker_db

    def test_get_ticker_non_existing(
        self, ticker_adapter: TickerAdapter, mock_session: Session
    ) -> None:
        """Test retrieving a non-existing ticker."""
        query_mock = MagicMock()
        filter_mock = MagicMock()
        cast("MagicMock", mock_session.query).return_value = query_mock
        cast("MagicMock", query_mock.filter).return_value = filter_mock
        cast("MagicMock", filter_mock.first).return_value = None

        result = ticker_adapter.get_ticker("MSFT")
        assert result is None

    def test_get_all_tickers(
        self, ticker_adapter: TickerAdapter, mock_session: Session
    ) -> None:
        """Test retrieving all tickers."""
        ticker_list = [MagicMock(spec=TickerDB), MagicMock(spec=TickerDB)]
        query_mock = MagicMock()
        cast("MagicMock", mock_session.query).return_value = query_mock
        cast("MagicMock", query_mock.all).return_value = ticker_list

        result = ticker_adapter.get_all_tickers()

        cast("MagicMock", mock_session.query).assert_called_once_with(TickerDB)
        cast("MagicMock", query_mock.all).assert_called_once()
        assert result == ticker_list

    def test_add_tickers_new(
        self, ticker_adapter: TickerAdapter, mock_session: Session
    ) -> None:
        """Test adding new tickers."""
        query_mock = MagicMock()
        filter_mock = MagicMock()
        cast("MagicMock", mock_session.query).return_value = query_mock
        cast("MagicMock", query_mock.filter).return_value = filter_mock
        cast("MagicMock", filter_mock.first).return_value = None
        add_mock = cast("MagicMock", mock_session.add)

        ticker_adapter.add_tickers("AAPL", 5)

        add_mock.assert_called_once()
        added_ticker = add_mock.call_args[0][0]
        assert added_ticker.ticker_name == "AAPL"

    def test_take_tickers_reduce_quantity(
        self,
        ticker_adapter: TickerAdapter,
        mock_session: Session,
        sample_ticker_db: MagicMock,
    ) -> None:
        """Test taking tickers and reducing quantity."""
        query_mock = MagicMock()
        filter_mock = MagicMock()
        cast("MagicMock", mock_session.query).return_value = query_mock
        cast("MagicMock", query_mock.filter).return_value = filter_mock
        cast("MagicMock", filter_mock.first).return_value = sample_ticker_db
        delete_mock = cast("MagicMock", mock_session.delete)

        ticker_adapter.take_tickers("AAPL", 5)

        delete_mock.assert_not_called()

    def test_take_tickers_delete_when_zero(
        self,
        ticker_adapter: TickerAdapter,
        mock_session: Session,
        sample_ticker_db: MagicMock,
    ) -> None:
        """Test taking tickers and deleting when quantity reaches zero."""
        query_mock = MagicMock()
        filter_mock = MagicMock()
        cast("MagicMock", mock_session.query).return_value = query_mock
        cast("MagicMock", query_mock.filter).return_value = filter_mock
        cast("MagicMock", filter_mock.first).return_value = sample_ticker_db
        delete_mock = cast("MagicMock", mock_session.delete)

        ticker_adapter.take_tickers("AAPL", 10)

        delete_mock.assert_called_once_with(sample_ticker_db)

    def test_take_tickers_non_existing(
        self, ticker_adapter: TickerAdapter, mock_session: Session
    ) -> None:
        """Test taking tickers that do not exist."""
        query_mock = MagicMock()
        filter_mock = MagicMock()
        cast("MagicMock", mock_session.query).return_value = query_mock
        cast("MagicMock", query_mock.filter).return_value = filter_mock
        cast("MagicMock", filter_mock.first).return_value = None
        delete_mock = cast("MagicMock", mock_session.delete)

        ticker_adapter.take_tickers("MSFT", 5)

        delete_mock.assert_not_called()
