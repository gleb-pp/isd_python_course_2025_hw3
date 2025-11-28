from exchange.infrastructure.adapters.deal_adapter import DealAdapter
from exchange.infrastructure.adapters.order_adapter import OrderAdapter
from exchange.infrastructure.db_models.orders import OrderDB, OrderType
from exchange.infrastructure.kafka.trade_producer import TradeProducer
from exchange.services.models.deals import Deal, DealResponse


class DealService:
    """Service layer for the Deals."""

    def __init__(self, orders: OrderAdapter, trade_producer: TradeProducer) -> None:
        self.orders = orders
        self.trade_producer = trade_producer
        self.deals = DealAdapter(orders.db)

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
            elif new_order.quantity > orders[0].quantity:
                self._process_deal(
                    seller_order=seller_order or orders[0],
                    buyer_order=buyer_order or orders[0],
                    price=orders[0].price,
                    quantity=orders[0].quantity,
                )
                new_order.quantity -= orders[0].quantity
                self.orders.db.delete(orders[0])
            else:
                self._process_deal(
                    seller_order=seller_order or orders[0],
                    buyer_order=buyer_order or orders[0],
                    price=orders[0].price,
                    quantity=orders[0].quantity,
                )
                self.orders.db.delete(new_order)
                self.orders.db.delete(orders[0])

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
        self.trade_producer.send_trade(
            DealResponse.model_validate(deal_db).model_dump()
        )
