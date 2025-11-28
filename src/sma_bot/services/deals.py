from sqlalchemy.orm import Session

from common.models.deals import DealResponse
from sma_bot.infrastructure.adapters.deal_adapter import DealAdapter


class DealService:
    """Service for processing the incoming deal information."""

    def __init__(self, db: Session, bot_id: int) -> None:
        self.db = db
        self.bot_id = bot_id
        self.deals = DealAdapter(db)

    def process_deal(self, deal_model: DealResponse) -> None:
        """Process incoming deal and save it to the database."""
        if self.bot_id in {deal_model.buyer_bot_id, deal_model.seller_bot_id}:
            self.deals.create_deal(deal_model)
            self.db.commit()
