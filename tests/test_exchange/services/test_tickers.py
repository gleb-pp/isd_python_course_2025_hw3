from typing import cast
from unittest.mock import MagicMock

import pytest
from sqlalchemy.orm import Session

from common.models.common import Success
from common.models.tickers import TickerBase
from exchange.infrastructure.adapters.tickers import TickerAdapter
from exchange.services.tickers import TickerService


class TestTickerService:
    """Test suite for TickerService."""

    @pytest.fixture
    def mock_db(self) -> Session:
        """Fixture for mocked SQLAlchemy session."""
        db = MagicMock(spec=Session)
        db.commit = MagicMock()
        return db

    @pytest.fixture
    def mock_ticker_adapter(self) -> TickerAdapter:
        """Fixture for mocked TickerAdapter."""
        return cast("MagicMock", MagicMock(spec=TickerAdapter))

    @pytest.fixture
    def ticker_service(
        self, mock_db: Session, mock_ticker_adapter: TickerAdapter
    ) -> TickerService:
        """Fixture for TickerService."""
        return TickerService(db=mock_db, ticker_adapter=mock_ticker_adapter)

    @pytest.fixture
    def sample_ticker_base(self) -> TickerBase:
        """Fixture for a sample TickerBase model."""
        return TickerBase(
            name="AAPL",
            base_price=150.0,
            current_price=155.0,
            emittent="Apple Inc.",
        )

    @pytest.fixture
    def sample_ticker_db(self) -> MagicMock:
        """Fixture for a mocked Ticker DB model."""
        ticker = MagicMock()
        ticker.name = "AAPL"
        ticker.base_price = 150.0
        ticker.current_price = 155.0
        ticker.emittent = "Apple Inc."
        return ticker

    def test_create_ticker(
        self,
        ticker_service: TickerService,
        mock_db: Session,
        mock_ticker_adapter: TickerAdapter,
        sample_ticker_base: TickerBase,
    ) -> None:
        """Test creating a new ticker."""
        ticker_service.create_ticker(sample_ticker_base)

        cast("MagicMock", mock_ticker_adapter.create_ticker).assert_called_once_with(
            sample_ticker_base
        )
        cast("MagicMock", mock_db.commit).assert_called_once()

    def test_remove_ticker(
        self,
        ticker_service: TickerService,
        mock_db: Session,
        mock_ticker_adapter: TickerAdapter,
        sample_ticker_db: MagicMock,
    ) -> None:
        """Test removing an existing ticker."""
        cast("MagicMock", mock_ticker_adapter.get_ticker).return_value = (
            sample_ticker_db
        )

        result = ticker_service.remove_ticker("AAPL")

        cast("MagicMock", mock_ticker_adapter.get_ticker).assert_called_once_with(
            "AAPL"
        )
        cast("MagicMock", mock_ticker_adapter.delete_ticker).assert_called_once_with(
            sample_ticker_db
        )
        cast("MagicMock", mock_db.commit).assert_called_once()
        assert isinstance(result, Success)
        assert result.success is True

    def test_get_active_tickers(
        self,
        ticker_service: TickerService,
        mock_ticker_adapter: TickerAdapter,
    ) -> None:
        """Test retrieving all active tickers."""
        mock_ticker_1 = MagicMock()
        mock_ticker_1.name = "AAPL"
        mock_ticker_1.base_price = 150.0
        mock_ticker_1.current_price = 155.0
        mock_ticker_1.emittent = "Apple Inc."

        mock_ticker_2 = MagicMock()
        mock_ticker_2.name = "MSFT"
        mock_ticker_2.base_price = 250.0
        mock_ticker_2.current_price = 260.0
        mock_ticker_2.emittent = "Microsoft"

        cast("MagicMock", mock_ticker_adapter.get_active_tickers).return_value = [
            mock_ticker_1,
            mock_ticker_2,
        ]

        result = ticker_service.get_active_tickers()

        cast("MagicMock", mock_ticker_adapter.get_active_tickers).assert_called_once()
        assert len(result) == 1 + 1
        assert all(isinstance(t, TickerBase) for t in result)
        assert result[0].name == "AAPL"
        assert result[1].name == "MSFT"
