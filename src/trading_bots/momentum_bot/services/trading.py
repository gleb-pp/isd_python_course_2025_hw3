from typing import cast

from sqlalchemy.orm import Session

from common.models.deals import DealResponse
from trading_bots.common.infrastructure.db_models.orders import OrderType
from trading_bots.common.services.trading import TradingService
from trading_bots.momentum_bot.settings.momentum import momentum_settings

from .models.momentum import Momentum


class MomentumTradingService(TradingService):
    """Service for analyzing tickers SMA."""

    def update_ticker_info(self, deal_model: DealResponse) -> None:
        """Update the ticker momentum with the incoming deal."""
        ticker_info = self.price_adapter.get_ticker_price_info(deal_model.ticker_name)
        if not ticker_info:
            ticker_info = Momentum(prices=[deal_model.price])
        ticker_momentum = cast("Momentum", ticker_info)

        ticker_momentum.prices.append(deal_model.price)
        if len(ticker_momentum.prices) > momentum_settings.price_periods:
            ticker_momentum.prices.pop(0)

        if (
            ticker_momentum.current_momentum
            or len(ticker_momentum.prices) >= momentum_settings.price_periods
        ):
            ticker_momentum.current_momentum = (
                ticker_momentum.prices[-1] / ticker_momentum.prices[0] - 1
            ) * 100

        self.price_adapter.update_ticker_price_info(
            deal_model.ticker_name, ticker_momentum
        )

    def analyze_ticker(self, ticker_name: str, db_conn: Session) -> None:
        """Analyze ticker momentum and make decisions if possible."""
        ticker_info = self.price_adapter.get_ticker_price_info(ticker_name)
        ticker_momentum = cast("Momentum", ticker_info)
        if not ticker_momentum or not ticker_momentum.current_momentum:
            self.logger.info(
                f"""
                Skipping the analyzing of the ticker {ticker_name}
                due to the insufficient number of deals.
                """
            )
            return

        current_price = ticker_momentum.prices[-1]

        if ticker_momentum.current_momentum >= momentum_settings.upper_band:
            self.logger.info(
                f"🎯 BUY SIGNAL: {ticker_name} - "
                f"Momentum({ticker_momentum.current_momentum:.2f}%) >= "
                f"Upper Band({momentum_settings.upper_band:.2f}%) - "
                f"Price: {current_price:.2f}"
            )
            self.order_service.remove_order(ticker_name, db_conn)
            self.order_service.create_order(
                ticker_name=ticker_name,
                position=self.portfolio_service.create_buy_order_position(ticker_name),
                order_type=OrderType.BUY,
                db_conn=db_conn,
            )
        elif ticker_momentum.current_momentum <= momentum_settings.lower_band:
            self.logger.info(
                f"🎯 SELL SIGNAL: {ticker_name} - "
                f"Momentum({ticker_momentum.current_momentum:.2f}%) <= "
                f"Lower Band({momentum_settings.lower_band:.2f}%) - "
                f"Price: {current_price:.2f}"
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
