import logging

from .models.ticker_info import BaseTickerInfo

logger = logging.getLogger(__name__)


class PriceService:
    """Container class for storing SMA."""

    def __init__(self) -> None:
        self.sma_data: dict[str, BaseTickerInfo] = {}

    def get_current_price(self, ticker_name: str) -> float | None:
        """Get current price for ticker."""
        if ticker_name in self.sma_data and self.sma_data[ticker_name].prices:
            return self.sma_data[ticker_name].prices[-1]
        return None

    def get_ticker_sma(self, ticker_name: str) -> BaseTickerInfo | None:
        """Get the ticker's SMA by its name."""
        if ticker_name in self.sma_data:
            return self.sma_data[ticker_name]
        return None

    def update_ticker_sma(self, ticker_name: str, sma: BaseTickerInfo) -> None:
        """Update price data from SMA service."""
        self.sma_data[ticker_name] = sma
        logger.info(f"SMA for the ticker {ticker_name} is updated.")
