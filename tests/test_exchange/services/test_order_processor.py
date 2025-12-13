import json
import logging
from collections.abc import Callable
from unittest.mock import MagicMock

import pytest
from confluent_kafka import Message
from sqlalchemy.orm import Session

from common.settings.kafka import kafka_settings
from exchange.infrastructure.kafka.deals_producer import DealsProducer
from exchange.services.order_processor import OrderProcessor


class TestOrderProcessor:
    """Test suite for OrderProcessor."""

    @pytest.fixture
    def mock_deals_producer(self) -> DealsProducer:
        """Fixture for mocked DealsProducer."""
        return MagicMock(spec=DealsProducer)

    @pytest.fixture
    def mock_order_service(self) -> MagicMock:
        """Fixture for mocked OrderService."""
        return MagicMock()

    @pytest.fixture
    def create_order_service(
        self, mock_order_service: MagicMock
    ) -> Callable[[Session, DealsProducer], MagicMock]:
        """Callable factory for OrderService."""
        return lambda _db, _producer: mock_order_service

    @pytest.fixture
    def mock_logger(self) -> logging.Logger:
        """Fixture for mocked logger."""
        return MagicMock(spec=logging.Logger)

    @pytest.fixture
    def order_processor(
        self,
        mock_deals_producer: DealsProducer,
        create_order_service: Callable[[Session, DealsProducer], MagicMock],
        mock_logger: logging.Logger,
    ) -> OrderProcessor:
        """Fixture for OrderProcessor."""
        return OrderProcessor(
            deals_producer=mock_deals_producer,
            create_order_service=create_order_service,
            logger=mock_logger,
        )

    @pytest.fixture
    def mock_db(self) -> Session:
        """Fixture for mocked SQLAlchemy session."""
        db = MagicMock(spec=Session)
        db.commit = MagicMock()
        db.rollback = MagicMock()
        return db

    @pytest.fixture
    def mock_msg(self) -> Message:
        """Fixture for a mocked Kafka Message."""
        msg = MagicMock(spec=Message)
        msg.error.return_value = None
        msg.value.return_value = json.dumps({"ticker_name": "AAPL"}).encode()
        msg.topic.return_value = kafka_settings.orders_create_topic
        return msg

    def test_initialization(
        self,
        order_processor: OrderProcessor,
        mock_deals_producer: DealsProducer,
        create_order_service: Callable[[Session, DealsProducer], MagicMock],
        mock_logger: logging.Logger,
    ) -> None:
        """Test OrderProcessor initialization."""
        assert order_processor.deals_producer == mock_deals_producer
        assert order_processor.create_order_service == create_order_service
        assert order_processor.logger == mock_logger

    @pytest.mark.parametrize(
        ("msg_value", "error"), [(None, None), (b"value", True), (None, True)]
    )
    def test_process_message_invalid_msg(
        self,
        order_processor: OrderProcessor,
        mock_db: Session,
        msg_value: bytes | None,
        error: MagicMock,
    ) -> None:
        """Test processing an invalid message."""
        msg = MagicMock(spec=Message)
        msg.value.return_value = msg_value
        msg.error.return_value = error
        assert order_processor.process_message(msg, mock_db) is False

    def test_process_message_create_order_success(
        self,
        order_processor: OrderProcessor,
        mock_db: Session,
        mock_msg: Message,
        mock_order_service: MagicMock,
    ) -> None:
        """Test processing a create order message successfully."""
        # overwrite topic & value for create
        mock_msg.topic.return_value = kafka_settings.orders_create_topic
        data = {
            "ticker_name": "AAPL",
            "order_type": "BUY",
            "price": 100,
            "quantity": 1,
            "bot_id": 1,
        }
        mock_msg.value.return_value = json.dumps(data).encode()

        result = order_processor.process_message(mock_msg, mock_db)

        mock_order_service.create_order.assert_called_once()
        mock_db.commit.assert_called_once()
        assert result is True

    def test_process_message_remove_order_success(
        self,
        order_processor: OrderProcessor,
        mock_db: Session,
        mock_msg: Message,
        mock_order_service: MagicMock,
    ) -> None:
        """Test processing a remove order message successfully."""
        mock_msg.topic.return_value = kafka_settings.orders_remove_topic
        data = {"ticker_name": "AAPL", "bot_id": 1}
        mock_msg.value.return_value = json.dumps(data).encode()

        result = order_processor.process_message(mock_msg, mock_db)

        mock_order_service.remove_order.assert_called_once()
        mock_db.commit.assert_called_once()
        assert result is True

    def test_process_message_unknown_topic(
        self, order_processor: OrderProcessor, mock_db: Session, mock_msg: Message
    ) -> None:
        """Test processing a message with an unknown topic."""
        mock_msg.topic.return_value = "unknown_topic"

        result = order_processor.process_message(mock_msg, mock_db)

        assert result is False
        order_processor.logger.error.assert_called_once()

    def test_process_message_exception_handling(
        self,
        order_processor: OrderProcessor,
        mock_db: Session,
        mock_msg: Message,
        mock_order_service: MagicMock,
    ) -> None:
        """Test exception handling during message processing."""
        mock_msg.topic.return_value = kafka_settings.orders_create_topic
        data = {
            "ticker_name": "AAPL",
            "order_type": "BUY",
            "price": 100,
            "quantity": 1,
            "bot_id": 1,
        }
        mock_msg.value.return_value = json.dumps(data).encode()
        mock_order_service.create_order.side_effect = Exception("fail")

        result = order_processor.process_message(mock_msg, mock_db)

        assert result is False
        mock_db.rollback.assert_called_once()
        order_processor.logger.exception.assert_called_once()
