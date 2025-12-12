import logging

from sqlalchemy.orm import Session

from common.models.deals import DealResponse
from common.models.orders import Position
from trading_bots.common.infrastructure.adapters.orders import OrderAdapter
from trading_bots.common.infrastructure.adapters.price import PriceAdapter
from trading_bots.common.infrastructure.adapters.tickers import TickerAdapter
from trading_bots.common.infrastructure.db_models.orders import OrderType
from trading_bots.common.services.order import OrderService
from trading_bots.common.settings.bot import bot_main_settings


class PortfolioService:
    """Service for processing portfolio operations."""

    def __init__(
        self,
        bot_id: int,
        order_service: OrderService,
        price_adapter: PriceAdapter,
        logger: logging.Logger | None = None,
    ) -> None:
        self.logger = logger or logging.getLogger(__name__)
        self.money = bot_main_settings.initial_money
        self.bot_id = bot_id
        self.order_service = order_service
        self.price_adapter = price_adapter
        self.deal_counter = 0

    def process_deal(self, deal_model: DealResponse, db_conn: Session) -> None:
        """Process the incoming deal message."""
        if self.bot_id == deal_model.buyer_bot_id:
            self._process_buy_deal(deal_model, db_conn)
        elif self.bot_id == deal_model.seller_bot_id:
            self._process_sell_deal(deal_model, db_conn)

        self.deal_counter += 1
        if self.deal_counter % bot_main_settings.portfolio_statistics_interval == 0:
            self.log_portfolio_status(db_conn)

    def _process_buy_deal(self, deal_model: DealResponse, db_conn: Session) -> None:
        """Process the message about the bot's buy deal."""
        # logging
        self.logger.info(
            f"🟢 BOT {self.bot_id} BOUGHT: {deal_model.quantity} "
            f"{deal_model.ticker_name} @ ${deal_model.price:.2f}"
        )
        # add the tickers bought
        tickers = TickerAdapter(db_conn)
        tickers.add_tickers(deal_model.ticker_name, deal_model.quantity)

        # take money spent
        self.money -= deal_model.price * deal_model.quantity

        # update the order
        self._update_order_quantity(deal_model, db_conn)

        self._check_unbalanced_orders(db_conn)

    def _process_sell_deal(self, deal_model: DealResponse, db_conn: Session) -> None:
        """Process the message about the bot's sell deal."""
        # logging
        self.logger.info(
            f"🔴 BOT {self.bot_id} SOLD: {deal_model.quantity} "
            f"{deal_model.ticker_name} @ ${deal_model.price:.2f}"
        )

        # add the tickers bought
        tickers = TickerAdapter(db_conn)
        tickers.take_tickers(deal_model.ticker_name, deal_model.quantity)

        # save money received
        self.money += deal_model.price * deal_model.quantity

        # update the order
        self._update_order_quantity(deal_model, db_conn)

    def _update_order_quantity(
        self, deal_model: DealResponse, db_conn: Session
    ) -> None:
        """Update the quantity for the order after the deal received."""
        orders = OrderAdapter(db_conn)
        order_db = orders.get_order(deal_model.ticker_name)
        if order_db:
            orders.update_order_quantity(
                order_db, order_db.quantity - deal_model.quantity
            )
            self.logger.info(
                f"""
                        BOT {self.bot_id} updated the quantity
                        for the orders of {deal_model.ticker_name},
                        new quantity = {order_db.quantity - deal_model.quantity}
                        """
            )

    def _check_unbalanced_orders(self, db_conn: Session) -> None:
        """Check if the current balance is not enough for some orders."""
        order_adapter = OrderAdapter(db_conn)
        order_list = order_adapter.get_all_orders()
        for order in order_list:
            if (
                order.order_type == OrderType.BUY
                and order.price * order.quantity > self.money
                and order.exchange_order_id
            ):
                self.logger.info(
                    f"""
                            BOT {self.bot_id} have no enought money
                            to pay for the order of {order.ticker_name}
                            """
                )
                self.order_service.remove_order(order.ticker_name, db_conn)
                self.order_service.create_order(
                    ticker_name=order.ticker_name,
                    position=self.create_buy_order_position(order.ticker_name),
                    order_type=OrderType.BUY,
                    db_conn=db_conn,
                )

    def create_buy_order_position(self, ticker_name: str) -> Position:
        """Find the optimal price and quantity to buy the provided ticker."""
        current_price = self.price_adapter.get_current_price(ticker_name)
        if not current_price:
            self.logger.warning(
                "Cannot form the order: no information about the prices."
            )
            return Position(price=0, quantity=0)
        price = current_price * bot_main_settings.buy_price_coef
        quantity = min(int(self.money // price), bot_main_settings.max_buy_quantity)
        return Position(price=price, quantity=quantity)

    def create_sell_order_position(
        self, ticker_name: str, db_conn: Session
    ) -> Position:
        """Find the optimal price and quantity to sell the provided ticker."""
        current_price = self.price_adapter.get_current_price(ticker_name)
        if not current_price:
            self.logger.warning(
                "Cannot form the order: no information about the prices."
            )
            return Position(price=0, quantity=0)
        ticker_adapter = TickerAdapter(db_conn)
        ticker = ticker_adapter.get_ticker(ticker_name)
        if not ticker:
            self.logger.warning("Cannot form the order: no tickers in the portfolio.")
            return Position(price=0, quantity=0)
        return Position(
            price=current_price * bot_main_settings.sell_price_coef,
            quantity=ticker.quantity,
        )

    def log_portfolio_status(self, db_conn: Session) -> None:
        """Log the portfolio profit."""
        ticker_adapter = TickerAdapter(db_conn)
        portfolio_value = self.money
        for ticker in ticker_adapter.get_all_tickers():
            current_price = self.price_adapter.get_current_price(ticker.ticker_name)
            if current_price:
                portfolio_value += ticker.quantity * current_price
        profit = portfolio_value - bot_main_settings.initial_money
        self.logger.info(
            f"📊 BOT {self.bot_id} PORTFOLIO: "
            f"Cash=${self.money:.2f}, "
            f"Profit=${profit:.2f}, "
            f"Total=${portfolio_value:.2f}"
        )
