import json
from unittest.mock import MagicMock

import pytest
from confluent_kafka import Message
from sqlalchemy.orm import Session

from common.models.deals import DealResponse
from trading_bots.common.services.deal_processor import DealProcessor
from trading_bots.common.services.manager import DealService


class TestDealProcessor:
    """Unit tests for DealProcessor."""

    @pytest.fixture
    def mock_trading_service(self) -> DealService:
        """Mock DealService."""
        return MagicMock(spec=DealService)

    @pytest.fixture
    def mock_logger(self) -> MagicMock:
        """Mock logger."""
        return MagicMock()

    @pytest.fixture
    def deal_processor(
        self, mock_trading_service: DealService, mock_logger: MagicMock
    ) -> DealProcessor:
        """Return DealProcessor instance with mocked dependencies."""
        return DealProcessor(trading_service=mock_trading_service, logger=mock_logger)

    @pytest.fixture
    def mock_db(self) -> Session:
        """Mock database session."""
        db = MagicMock(spec=Session)
        db.commit = MagicMock()
        db.rollback = MagicMock()
        return db

    @pytest.fixture
    def mock_msg(self) -> Message:
        """Mock Kafka message."""
        msg = MagicMock(spec=Message)
        msg.error.return_value = False
        return msg

    def test_process_kafka_deal_none_msg(
        self, deal_processor: DealProcessor, mock_db: Session
    ) -> None:
        """Test processing when message is None."""
        result = deal_processor.process_kafka_deal(None, mock_db)
        assert result is False

    def test_process_kafka_deal_error_msg(
        self, deal_processor: DealProcessor, mock_msg: Message, mock_db: Session
    ) -> None:
        """Test processing when message has an error."""
        mock_msg.error.return_value = True
        result = deal_processor.process_kafka_deal(mock_msg, mock_db)
        assert result is False

    def test_process_kafka_deal_none_value(
        self, deal_processor: DealProcessor, mock_msg: Message, mock_db: Session
    ) -> None:
        """Test processing when message value is None."""
        mock_msg.value.return_value = None
        result = deal_processor.process_kafka_deal(mock_msg, mock_db)
        assert result is False

    def test_process_kafka_deal_success(
        self,
        deal_processor: DealProcessor,
        mock_msg: Message,
        mock_db: Session,
        mock_trading_service: DealService,
    ) -> None:
        """Test successful processing of a Kafka deal message."""
        data = {
            "ticker_name": "AAPL",
            "price": 100,
            "quantity": 5,
            "seller_bot_id": 1,
            "buyer_bot_id": 2,
        }
        msg_bytes = json.dumps(data).encode("utf-8")
        mock_msg.value.return_value = msg_bytes

        # Мокаем DealResponse.model_validate чтобы вернуть объект
        mock_deal = MagicMock(spec=DealResponse)
        original_model_validate = DealResponse.model_validate
        DealResponse.model_validate = MagicMock(return_value=mock_deal)

        result = deal_processor.process_kafka_deal(mock_msg, mock_db)

        DealResponse.model_validate.assert_called_once()
        mock_trading_service.process_deal.assert_called_once_with(mock_deal, mock_db)
        mock_db.commit.assert_called_once()
        assert result is True

        # Восстанавливаем оригинальный метод
        DealResponse.model_validate = original_model_validate

    def test_process_kafka_deal_exception(
        self,
        deal_processor: DealProcessor,
        mock_msg: Message,
        mock_db: Session,
        mock_logger: MagicMock,
    ) -> None:
        """Test processing when an exception occurs."""
        data = {
            "ticker_name": "AAPL",
            "price": 100,
            "quantity": 5,
            "seller_bot_id": 1,
            "buyer_bot_id": 2,
        }
        msg_bytes = json.dumps(data).encode("utf-8")
        mock_msg.value.return_value = msg_bytes

        # Мокаем DealResponse.model_validate чтобы вызвать исключение
        original_model_validate = DealResponse.model_validate
        DealResponse.model_validate = MagicMock(side_effect=Exception("Test error"))

        result = deal_processor.process_kafka_deal(mock_msg, mock_db)

        mock_db.rollback.assert_called_once()
        mock_logger.exception.assert_called_once()
        assert result is False

        # Восстанавливаем оригинальный метод
        DealResponse.model_validate = original_model_validate
