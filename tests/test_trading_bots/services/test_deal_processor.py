import json
from typing import cast
from unittest.mock import MagicMock, patch

import pytest
from confluent_kafka import Message
from sqlalchemy.orm import Session

from common.models.deals import DealResponse
from trading_bots.common.services.deal_processor import DealProcessor
from trading_bots.common.services.manager import DealService


class TestDealProcessor:
    """Unit tests for DealProcessor."""

    @pytest.fixture
    def mock_trading_service(self) -> MagicMock:
        """Mock DealService."""
        return MagicMock(spec=DealService)

    @pytest.fixture
    def mock_logger(self) -> MagicMock:
        """Mock logger."""
        return MagicMock()

    @pytest.fixture
    def deal_processor(
        self, mock_trading_service: MagicMock, mock_logger: MagicMock
    ) -> DealProcessor:
        """Return DealProcessor instance with mocked dependencies."""
        return DealProcessor(
            trading_service=cast("DealService", mock_trading_service),
            logger=mock_logger,
        )

    @pytest.fixture
    def mock_db(self) -> MagicMock:
        """Mock database session."""
        db = MagicMock(spec=Session)
        db.commit = MagicMock()
        db.rollback = MagicMock()
        return db

    @pytest.fixture
    def mock_msg(self) -> MagicMock:
        """Mock Kafka message."""
        msg = MagicMock(spec=Message)

        # Явно кастим методы, чтобы mypy знал, что это mock'и
        cast("MagicMock", msg.error).return_value = False
        cast("MagicMock", msg.value).return_value = None

        return msg

    def test_process_kafka_deal_none_msg(
        self, deal_processor: DealProcessor, mock_db: MagicMock
    ) -> None:
        """Test processing when message is None."""
        result = deal_processor.process_kafka_deal(cast("Message", None), mock_db)
        assert result is False

    def test_process_kafka_deal_error_msg(
        self, deal_processor: DealProcessor, mock_msg: MagicMock, mock_db: MagicMock
    ) -> None:
        """Test processing when message has an error."""
        cast("MagicMock", mock_msg.error).return_value = True

        result = deal_processor.process_kafka_deal(cast("Message", mock_msg), mock_db)
        assert result is False

    def test_process_kafka_deal_none_value(
        self, deal_processor: DealProcessor, mock_msg: MagicMock, mock_db: MagicMock
    ) -> None:
        """Test processing when message value is None."""
        cast("MagicMock", mock_msg.value).return_value = None

        result = deal_processor.process_kafka_deal(cast("Message", mock_msg), mock_db)
        assert result is False

    def test_process_kafka_deal_success(
        self,
        deal_processor: DealProcessor,
        mock_msg: MagicMock,
        mock_db: MagicMock,
        mock_trading_service: MagicMock,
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
        cast("MagicMock", mock_msg.value).return_value = msg_bytes

        mock_deal = MagicMock(spec=DealResponse)

        with patch.object(
            DealResponse,
            "model_validate",
            MagicMock(return_value=mock_deal),
        ) as model_validate_mock:
            result = deal_processor.process_kafka_deal(
                cast("Message", mock_msg), mock_db
            )

        model_validate_mock.assert_called_once()
        cast("MagicMock", mock_trading_service.process_deal).assert_called_once_with(
            mock_deal, mock_db
        )
        mock_db.commit.assert_called_once()
        assert result is True

    def test_process_kafka_deal_exception(
        self,
        deal_processor: DealProcessor,
        mock_msg: MagicMock,
        mock_db: MagicMock,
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
        cast("MagicMock", mock_msg.value).return_value = msg_bytes

        with patch.object(
            DealResponse,
            "model_validate",
            MagicMock(side_effect=Exception("Test error")),
        ):
            result = deal_processor.process_kafka_deal(
                cast("Message", mock_msg), mock_db
            )

        mock_db.rollback.assert_called_once()
        cast("MagicMock", mock_logger.exception).assert_called_once()
        assert result is False
