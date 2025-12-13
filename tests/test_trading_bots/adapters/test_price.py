import logging
from typing import cast
from unittest.mock import MagicMock

import pytest

from trading_bots.common.infrastructure.adapters.price import PriceAdapter
from trading_bots.common.services.models.ticker_price_info import TickerPriceInfo


class TestPriceAdapter:
    """Test suite for PriceAdapter."""

    @pytest.fixture
    def mock_logger(self) -> logging.Logger:
        """Mock logger."""
        return MagicMock(spec=logging.Logger)

    @pytest.fixture
    def price_adapter(self, mock_logger: logging.Logger) -> PriceAdapter:
        """Return PriceAdapter instance with mocked logger."""
        return PriceAdapter(logger=mock_logger)

    @pytest.fixture
    def sample_ticker_info(self) -> TickerPriceInfo:
        """Return a sample TickerPriceInfo."""
        # Передаем только существующие поля конструктора
        return TickerPriceInfo(prices=[100.0, 102.5, 101.0])

    def test_initialization(
        self, price_adapter: PriceAdapter, mock_logger: logging.Logger
    ) -> None:
        """Test that adapter is initialized correctly."""
        assert price_adapter.logger == mock_logger
        assert isinstance(price_adapter.tickers_data, dict)
        assert price_adapter.tickers_data == {}

    def test_get_current_price_non_existing_ticker(
        self, price_adapter: PriceAdapter
    ) -> None:
        """Test returning None if ticker does not exist."""
        result = price_adapter.get_current_price("MSFT")
        assert result is None

    def test_get_current_price_empty_prices(self, price_adapter: PriceAdapter) -> None:
        """Test returning None if prices list is empty."""
        price_adapter.tickers_data["AAPL"] = TickerPriceInfo(prices=[])
        result = price_adapter.get_current_price("AAPL")
        assert result is None

    def test_get_ticker_price_info_existing_ticker(
        self, price_adapter: PriceAdapter, sample_ticker_info: TickerPriceInfo
    ) -> None:
        """Test retrieving existing ticker price info."""
        price_adapter.tickers_data["AAPL"] = sample_ticker_info
        result = price_adapter.get_ticker_price_info("AAPL")
        assert result == sample_ticker_info

    def test_get_ticker_price_info_non_existing_ticker(
        self, price_adapter: PriceAdapter
    ) -> None:
        """Test returning None if ticker does not exist."""
        result = price_adapter.get_ticker_price_info("MSFT")
        assert result is None

    def test_update_ticker_price_info(
        self, price_adapter: PriceAdapter, sample_ticker_info: TickerPriceInfo
    ) -> None:
        """Test updating ticker price info."""
        price_adapter.update_ticker_price_info("AAPL", sample_ticker_info)

        assert "AAPL" in price_adapter.tickers_data
        assert price_adapter.tickers_data["AAPL"] == sample_ticker_info

        mock_logger = cast("MagicMock", price_adapter.logger)
        mock_logger.info.assert_called_once_with("SMA for the ticker AAPL is updated.")
