from sqlalchemy.orm import Session

from exchange.infrastructure.db_models.deals import DealDB
from exchange.services.models.deals import Deal


class DealAdapter:
    """Adapter for working with deals."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def create_deal(self, deal_model: Deal) -> DealDB:
        """Create a new deal in the database and return its ID."""
        deal = DealDB(
            ticker_name=deal_model.ticker_name,
            price=deal_model.price,
            quantity=deal_model.quantity,
            seller_bot_id=deal_model.seller_bot_id,
            buyer_bot_id=deal_model.buyer_bot_id,
        )
        self.db.add(deal)
        self.db.flush()
        return deal
