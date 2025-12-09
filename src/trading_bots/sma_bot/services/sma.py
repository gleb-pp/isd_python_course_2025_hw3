import logging
from typing import cast

from sqlalchemy.orm import Session

from common.models.deals import DealResponse
from trading_bots.common.infrastructure.db_models.orders import OrderType
from trading_bots.common.services.order import OrderService
from trading_bots.common.services.portfolio import PortfolioService
from trading_bots.common.services.price import PriceService
from trading_bots.sma_bot.settings.sma import sma_settings

from .models.sma import SMA

logger = logging.getLogger(__name__)


class SMAService:
    """Service for analyzing tickers SMA."""

    def __init__(
        self,
        order_service: OrderService,
        portfolio_service: PortfolioService,
        price_service: PriceService,
    ) -> None:
        self.order_service = order_service
        self.portfolio_service = portfolio_service
        self.price_service = price_service

    def update_ticker_sma(self, deal_model: DealResponse) -> None:
        """Update the ticker SMA with the incoming deal."""
        ticker_sma = self.price_service.get_ticker_sma(deal_model.ticker_name)
        if not ticker_sma:
            ticker_sma = SMA(prices=[deal_model.price])
        ticker_sma = cast("SMA", ticker_sma)

        ticker_sma.prices.append(deal_model.price)
        if len(ticker_sma.prices) > sma_settings.long_period:
            ticker_sma.prices.pop(0)

        if ticker_sma.short_sma or len(ticker_sma.prices) >= sma_settings.short_period:
            short_list = ticker_sma.prices[(-sma_settings.short_period) :]
            ticker_sma.old_short_sma = ticker_sma.short_sma
            ticker_sma.short_sma = sum(short_list) / len(short_list)

        if ticker_sma.long_sma or len(ticker_sma.prices) >= sma_settings.long_period:
            long_list = ticker_sma.prices[-sma_settings.long_period :]
            ticker_sma.old_long_sma = ticker_sma.long_sma
            ticker_sma.long_sma = sum(long_list) / len(long_list)

        self.price_service.update_ticker_sma(deal_model.ticker_name, ticker_sma)

    def analyze_sma(self, ticker_name: str, db_conn: Session) -> None:
        """Analyze ticker SMA and make decisions if possible."""
        ticker_sma = self.price_service.get_ticker_sma(ticker_name)
        ticker_sma = cast("SMA", ticker_sma)
        if (
            not ticker_sma
            or not ticker_sma.old_long_sma
            or not ticker_sma.long_sma
            or not ticker_sma.old_short_sma
            or not ticker_sma.short_sma
        ):
            logger.info(
                f"""
                        Skipping the analyzing of the ticker {ticker_name}
                        due to the insufficient number of deals.
                        """
            )
            return
        if (
            ticker_sma.old_short_sma <= ticker_sma.old_long_sma
            and ticker_sma.short_sma > ticker_sma.long_sma
        ):
            logger.info(
                f"🎯 BUY SIGNAL: {ticker_name} - "
                f"SMA20({ticker_sma.short_sma:.2f}) > SMA50({ticker_sma.long_sma:.2f})"
            )
            self.order_service.remove_order(ticker_name, db_conn)
            self.order_service.create_order(
                ticker_name=ticker_name,
                position=self.portfolio_service.create_buy_order_position(ticker_name),
                order_type=OrderType.BUY,
                db_conn=db_conn,
            )
        if (
            ticker_sma.old_short_sma >= ticker_sma.old_long_sma
            and ticker_sma.short_sma < ticker_sma.long_sma
        ):
            logger.info(
                f"🎯 SELL SIGNAL: {ticker_name} - "
                f"SMA20({ticker_sma.short_sma:.2f}) < SMA50({ticker_sma.long_sma:.2f})"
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
