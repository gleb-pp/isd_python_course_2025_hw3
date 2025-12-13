import logging

from common.models.deals import Deal, DealResponse
from exchange.infrastructure.adapters.deals import DealAdapter
from exchange.infrastructure.adapters.orders import OrderAdapter
from exchange.infrastructure.db_models.orders import OrderDB, OrderType
from exchange.infrastructure.kafka.deals_producer import DealsProducer
from exchange.metrics import deals_total, deals_turnover_total, deals_volume_total


class DealService:
    """Service layer for the Deals."""

    def __init__(
        self,
        order_adapter: OrderAdapter,
        deals_producer: DealsProducer,
        deal_adapter: DealAdapter,
        logger: logging.Logger | None = None,
    ) -> None:
        self.logger = logger or logging.getLogger(__name__)
        self.orders = order_adapter
        self.deals_producer = deals_producer
        self.deals = deal_adapter

    def search_deals(self, new_order: OrderDB) -> None:
        """Check if there are some orders to process."""
        if new_order.order_type == OrderType.BUY:
            orders = self.orders.get_sell_orders_less_than(new_order.price)
            buyer_order = new_order
            seller_order = None
        else:
            orders = self.orders.get_buy_orders_greater_than(new_order.price)
            seller_order = new_order
            buyer_order = None
        while orders:
            if new_order.quantity < orders[0].quantity:
                self._process_deal(
                    seller_order=seller_order or orders[0],
                    buyer_order=buyer_order or orders[0],
                    price=orders[0].price,
                    quantity=new_order.quantity,
                )
                orders[0].quantity -= new_order.quantity
                self.orders.db.delete(new_order)
                break
            if new_order.quantity > orders[0].quantity:
                self._process_deal(
                    seller_order=seller_order or orders[0],
                    buyer_order=buyer_order or orders[0],
                    price=orders[0].price,
                    quantity=orders[0].quantity,
                )
                new_order.quantity -= orders[0].quantity
                self.orders.db.delete(orders[0])
                del orders[0]
            else:
                self._process_deal(
                    seller_order=seller_order or orders[0],
                    buyer_order=buyer_order or orders[0],
                    price=orders[0].price,
                    quantity=orders[0].quantity,
                )
                self.orders.db.delete(new_order)
                self.orders.db.delete(orders[0])
                break

    def _process_deal(
        self, seller_order: OrderDB, buyer_order: OrderDB, price: float, quantity: int
    ) -> None:
        deal_model = Deal(
            ticker_name=seller_order.ticker_name,
            price=price,
            quantity=quantity,
            seller_bot_id=seller_order.bot_id,
            buyer_bot_id=buyer_order.bot_id,
        )
        deal_db = self.deals.create_deal(deal_model)
        self.logger.info(
            f"BOT {buyer_order.bot_id} BOUGHT: {deal_model.quantity} "
            f"{deal_model.ticker_name} @ ${deal_model.price:.2f}"
        )
        deals_total.inc()
        deals_volume_total.inc(quantity)
        deals_turnover_total.inc(price * quantity)
        self.deals_producer.send_deal(DealResponse.model_validate(deal_db).model_dump())
