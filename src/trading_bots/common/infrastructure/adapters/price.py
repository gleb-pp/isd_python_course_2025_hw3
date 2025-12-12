import logging

from trading_bots.common.services.models.ticker_price_info import TickerPriceInfo


class PriceAdapter:
    """Container class for storing info about ticker's prices."""

    def __init__(self, logger: logging.Logger | None = None) -> None:
        self.logger = logger or logging.getLogger(__name__)
        self.tickers_data: dict[str, TickerPriceInfo] = {}

    def get_current_price(self, ticker_name: str) -> float | None:
        """Get current price for ticker."""
        if ticker_name in self.tickers_data and self.tickers_data[ticker_name].prices:
            return self.tickers_data[ticker_name].prices[-1]
        return None

    def get_ticker_price_info(self, ticker_name: str) -> TickerPriceInfo | None:
        """Get the ticker's info by its name."""
        if ticker_name in self.tickers_data:
            return self.tickers_data[ticker_name]
        return None

    def update_ticker_price_info(
        self, ticker_name: str, ticker_info: TickerPriceInfo
    ) -> None:
        """Update price data from the trading service."""
        self.tickers_data[ticker_name] = ticker_info
        self.logger.info(f"SMA for the ticker {ticker_name} is updated.")
