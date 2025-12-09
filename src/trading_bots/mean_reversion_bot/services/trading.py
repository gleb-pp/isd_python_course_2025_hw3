import logging
from statistics import stdev
from typing import cast

from sqlalchemy.orm import Session

from common.models.deals import DealResponse
from trading_bots.common.infrastructure.db_models.orders import OrderType
from trading_bots.common.services.trading import TradingService
from trading_bots.mean_reversion_bot.settings.mean_reversion import (
    mean_reversion_setting,
)

from .models.sma import SMA

logger = logging.getLogger(__name__)


class MeanReversionTradingService(TradingService):
    """Service for analyzing tickers SMA."""

    def update_ticker_info(self, deal_model: DealResponse) -> None:
        """Update the ticker SMA with the incoming deal."""
        ticker_sma = self.price_service.get_ticker_info(deal_model.ticker_name)
        if not ticker_sma:
            ticker_sma = SMA(prices=[deal_model.price])
        ticker_sma = cast("SMA", ticker_sma)

        ticker_sma.prices.append(deal_model.price)
        if len(ticker_sma.prices) > mean_reversion_setting.price_history_storage:
            ticker_sma.prices.pop(0)

        if (
            ticker_sma.current_sma
            or len(ticker_sma.prices) >= mean_reversion_setting.sma_period
        ):
            long_list = ticker_sma.prices[-mean_reversion_setting.sma_period :]
            ticker_sma.current_sma = sum(long_list) / len(long_list)

        self.price_service.update_ticker_info(deal_model.ticker_name, ticker_sma)

    def analyze_ticker(self, ticker_name: str, db_conn: Session) -> None:
        """Analyze ticker SMA and make decisions if possible."""
        ticker_sma = self.price_service.get_ticker_info(ticker_name)
        ticker_sma = cast("SMA", ticker_sma)
        if not ticker_sma or not ticker_sma.current_sma:
            logger.info(
                f"""
                Skipping the analyzing of the ticker {ticker_name}
                due to the insufficient number of deals.
                """
            )
            return
        # calculating Bollinger Bands
        std_dev = stdev(ticker_sma.prices)
        upper_band = ticker_sma.current_sma + (2 * std_dev)
        lower_band = ticker_sma.current_sma - (2 * std_dev)
        current_price = ticker_sma.prices[-1]

        if current_price <= lower_band:
            logger.info(
                f"🎯 BUY SIGNAL: {ticker_name} - "
                f"Price({current_price:.2f}) <= Lower Band({lower_band:.2f}) - "
                f"SMA({ticker_sma.current_sma:.2f}) - Upper Band({upper_band:.2f})"
            )
            self.order_service.remove_order(ticker_name, db_conn)
            self.order_service.create_order(
                ticker_name=ticker_name,
                position=self.portfolio_service.create_buy_order_position(ticker_name),
                order_type=OrderType.BUY,
                db_conn=db_conn,
            )
        elif current_price >= upper_band:
            logger.info(
                f"🎯 SELL SIGNAL: {ticker_name} - "
                f"Price({current_price:.2f}) >= Upper Band({upper_band:.2f}) - "
                f"SMA({ticker_sma.current_sma:.2f}) - Lower Band({lower_band:.2f})"
            )
            self.order_service.remove_order(ticker_name, db_conn)
            self.order_service.create_order(
                ticker_name=ticker_name,
                position=self.portfolio_service.create_sell_order_position(
                    ticker_name=ticker_name, db_conn=db_conn
                ),
                order_type=OrderType.SELL,
                db_conn=db_conn,
            )
