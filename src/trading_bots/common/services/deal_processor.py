import json
import logging

from confluent_kafka import Message
from sqlalchemy.orm import Session

from common.models.deals import DealResponse
from trading_bots.common.services.manager import DealService


class DealProcessor:
    """Service to process the incoming kafka deal messages."""

    def __init__(
        self, trading_service: DealService, logger: logging.Logger | None = None
    ) -> None:
        self.trading_service = trading_service
        self.logger = logger or logging.getLogger(__name__)

    def process_kafka_deal(self, msg: Message, db_conn: Session) -> bool:
        """Get the message from kafka and process the deal."""
        if msg is None or msg.error():
            return False
        msg_value = msg.value()
        if msg_value is None:
            return False
        try:
            data = json.loads(msg_value.decode("utf-8"))
            deal = DealResponse.model_validate(data)
            self.trading_service.process_deal(deal, db_conn)
            db_conn.commit()
        except Exception:
            self.logger.exception("Error processing deal message")
            db_conn.rollback()
            return False
        else:
            return True
