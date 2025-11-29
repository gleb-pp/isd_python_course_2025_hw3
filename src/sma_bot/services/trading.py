import logging
from contextlib import contextmanager

from sqlalchemy.orm import Session

from common.models.deals import DealResponse
from common.models.orders import Order, OrderID
from sma_bot.db import db
from sma_bot.infrastructure.adapters.order_adapter import OrderAdapter
from sma_bot.infrastructure.adapters.ticker_adapter import TickerAdapter
from sma_bot.infrastructure.db_models.orders import OrderType
from sma_bot.infrastructure.kafka.order_producer import OrderProducer
from sma_bot.services.models.sma import SMA
from sma_bot.settings.bot import bot_settings

logger = logging.getLogger(__name__)


class TradingService:
    """Service for creating orders and processing them."""

    def __init__(self, bot_id: int, order_producer: OrderProducer) -> None:
        self.bot_id = bot_id
        self.order_producer = order_producer
        self.money = bot_settings.initial_money
        self.sma_data: dict[str, SMA] = {}

    def process_deal(self, deal_model: DealResponse) -> None:
        """Process the incoming deal received from the exchange server."""
        with contextmanager(db.get_db)() as db_conn:
            if self.bot_id == deal_model.buyer_bot_id:
                self._process_bot_buy_deal(deal_model, db_conn)
            elif self.bot_id == deal_model.seller_bot_id:
                self._process_bot_sell_deal(deal_model, db_conn)
            else:
                self._update_ticker_sma(deal_model)
                self._analyze_sma(deal_model.ticker_name, db_conn)
            db_conn.commit()

    def _process_bot_buy_deal(self, deal_model: DealResponse, db_conn: Session) -> None:
        # logging
        logger.info(
            f"🟢 BOT {self.bot_id} BOUGHT: {deal_model.quantity} "
            f"{deal_model.ticker_name} @ ${deal_model.price:.2f}"
        )
        # add the tickers bought
        tickers = TickerAdapter(db_conn)
        tickers.add_tickers(deal_model.ticker_name, deal_model.quantity)

        # take money spent
        self.money -= deal_model.price

        # update the order
        orders = OrderAdapter(db_conn)
        order_db = orders.get_order(deal_model.ticker_name)
        if order_db:
            orders.update_order_quantity(
                order_db, order_db.quantity - deal_model.quantity
            )

        self._check_unbalanced_orders(db_conn)

    def _process_bot_sell_deal(
        self, deal_model: DealResponse, db_conn: Session
    ) -> None:
        # logging
        logger.info(
            f"🔴 BOT {self.bot_id} SOLD: {deal_model.quantity} "
            f"{deal_model.ticker_name} @ ${deal_model.price:.2f}"
        )

        # add the tickers bought
        tickers = TickerAdapter(db_conn)
        tickers.take_tickers(deal_model.ticker_name, deal_model.quantity)

        # save money received
        self.money += deal_model.price

        # update the order
        orders = OrderAdapter(db_conn)
        order_db = orders.get_order(deal_model.ticker_name)
        if order_db:
            orders.update_order_quantity(
                order_db, order_db.quantity - deal_model.quantity
            )

    def _check_unbalanced_orders(self, db_conn: Session) -> None:
        order_adapter = OrderAdapter(db_conn)
        order_list = order_adapter.get_all_orders()
        for order in order_list:
            if (
                order.order_type == OrderType.BUY
                and order.price * order.quantity < self.money
                and order.exchange_order_id
            ):
                self._remove_order(order.ticker_name, db_conn)
                self._create_buy_order(order.ticker_name, db_conn)

    def _update_ticker_sma(self, deal_model: DealResponse) -> None:
        """Update the ticker SMA with the incoming deal."""
        if deal_model.ticker_name not in self.sma_data:
            self.sma_data[deal_model.ticker_name] = SMA(prices=[deal_model.price])
        ticker_sma = self.sma_data[deal_model.ticker_name]

        ticker_sma.prices.append(deal_model.price)
        if len(ticker_sma.prices) > bot_settings.long_period:
            ticker_sma.prices.pop(0)

        if ticker_sma.short_sma or len(ticker_sma.prices) >= bot_settings.short_period:
            short_list = ticker_sma.prices[(-bot_settings.short_period) :]
            ticker_sma.old_short_sma = ticker_sma.short_sma
            ticker_sma.short_sma = sum(short_list) / len(short_list)

        if ticker_sma.long_sma or len(ticker_sma.prices) >= bot_settings.long_period:
            ticker_sma.old_long_sma = ticker_sma.long_sma
            ticker_sma.long_sma = sum(ticker_sma.prices) / len(ticker_sma.prices)

        self.sma_data[deal_model.ticker_name] = ticker_sma

    def _analyze_sma(self, ticker_name: str, db_conn: Session) -> None:
        """Analyze ticker SMA and make desicions if possible."""
        ticker_sma = self.sma_data[ticker_name]
        if (
            not ticker_sma.old_long_sma
            or not ticker_sma.long_sma
            or not ticker_sma.old_short_sma
            or not ticker_sma.short_sma
        ):
            return
        if (
            ticker_sma.old_short_sma <= ticker_sma.old_long_sma
            and ticker_sma.short_sma > ticker_sma.long_sma
        ):
            logger.info(
                f"🎯 BUY SIGNAL: {ticker_name} - "
                f"SMA20({ticker_sma.short_sma:.2f}) > SMA50({ticker_sma.long_sma:.2f})"
            )
            self._remove_order(ticker_name, db_conn)
            self._create_buy_order(ticker_name=ticker_name, db_conn=db_conn)
        if (
            ticker_sma.old_short_sma >= ticker_sma.old_long_sma
            and ticker_sma.short_sma < ticker_sma.long_sma
        ):
            logger.info(
                f"🎯 SELL SIGNAL: {ticker_name} - "
                f"SMA20({ticker_sma.short_sma:.2f}) < SMA50({ticker_sma.long_sma:.2f})"
            )
            self._remove_order(ticker_name, db_conn)
            self._create_sell_order(ticker_name, db_conn)

    def _create_buy_order(self, ticker_name: str, db_conn: Session) -> None:
        ticker_sma = self.sma_data[ticker_name]
        price = ticker_sma.prices[-1] * bot_settings.buy_price_coef
        quantity = min(int(self.money // price), bot_settings.max_buy_quantity)
        if quantity <= 0:
            return
        order = Order(
            ticker_name=ticker_name,
            order_type="BUY",
            quantity=quantity,
            price=price,
            bot_id=self.bot_id,
        )
        order_adapter = OrderAdapter(db_conn)
        order_adapter.create_order(order)
        self.order_producer.send_create_order(order.model_dump())
        logger.info(
            f"📈 BOT {self.bot_id} CREATING BUY ORDER: "
            f"{quantity} {ticker_name} @ ${price:.2f}"
        )

    def _create_sell_order(self, ticker_name: str, db_conn: Session) -> None:
        ticker_adapter = TickerAdapter(db_conn)
        ticker = ticker_adapter.get_ticker(ticker_name)
        if not ticker:
            return
        ticker_sma = self.sma_data[ticker_name]
        price = ticker_sma.prices[-1] * bot_settings.sell_price_coef
        quantity = ticker.quantity
        order = Order(
            ticker_name=ticker_name,
            order_type="SELL",
            quantity=quantity,
            price=price,
            bot_id=self.bot_id,
        )
        order_adapter = OrderAdapter(db_conn)
        order_adapter.create_order(order)
        self.order_producer.send_create_order(order.model_dump())
        logger.info(
            f"📉 BOT {self.bot_id} CREATING SELL ORDER: "
            f"{quantity} {ticker_name} @ ${price:.2f}"
        )

    def _remove_order(self, ticker_name: str, db_conn: Session) -> None:
        order_adapter = OrderAdapter(db_conn)
        order_db = order_adapter.get_order(ticker_name)
        if not order_db:
            return
        order_id = OrderID(ticker_name=order_db.ticker_name, bot_id=self.bot_id)
        self.order_producer.send_remove_order(
            OrderID.model_validate(order_id).model_dump()
        )
        order_adapter.delete_order(order_db)

    def _log_portfolio_stats(self, db_conn: Session) -> None:
        """Log the portfolio profit."""
        ticker_adapter = TickerAdapter(db_conn)
        portfolio_value = self.money
        for ticker in ticker_adapter.get_all_tickers():
            if (
                ticker.ticker_name in self.sma_data
                and self.sma_data[ticker.ticker_name].prices
            ):
                current_price = self.sma_data[ticker.ticker_name].prices[-1]
                portfolio_value += ticker.quantity * current_price
        profit = portfolio_value - bot_settings.initial_money
        logger.info(
            f"📊 BOT {self.bot_id} PORTFOLIO: "
            f"Cash=${self.money:.2f}, "
            f"Profit=${profit:.2f}, "
            f"Total=${portfolio_value:.2f}"
        )
