import json
import logging
from collections.abc import Callable
from typing import cast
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
    def mock_deals_producer(self) -> MagicMock:
        """Mock DealsProducer."""
        return MagicMock(spec=DealsProducer)

    @pytest.fixture
    def mock_order_service(self) -> MagicMock:
        """Mock OrderService."""
        return MagicMock()

    @pytest.fixture
    def create_order_service(
        self, mock_order_service: MagicMock
    ) -> Callable[[Session, DealsProducer], MagicMock]:
        """Create mocked OrderService."""
        return lambda _db, _producer: mock_order_service

    @pytest.fixture
    def mock_logger(self) -> MagicMock:
        """Mock logger."""
        return MagicMock(spec=logging.Logger)

    @pytest.fixture
    def order_processor(
        self,
        mock_deals_producer: MagicMock,
        create_order_service: Callable[[Session, DealsProducer], MagicMock],
        mock_logger: MagicMock,
    ) -> OrderProcessor:
        """OrderProcessor with mocked dependencies."""
        return OrderProcessor(
            deals_producer=cast("DealsProducer", mock_deals_producer),
            create_order_service=create_order_service,
            logger=cast("logging.Logger", mock_logger),
        )

    @pytest.fixture
    def mock_db(self) -> MagicMock:
        """Mock SQLAlchemy session."""
        db = MagicMock(spec=Session)
        db.commit = MagicMock()
        db.rollback = MagicMock()
        return db

    @pytest.fixture
    def mock_msg(self) -> MagicMock:
        """Mock Kafka Message."""
        msg = MagicMock(spec=Message)

        cast("MagicMock", msg.error).return_value = None
        cast("MagicMock", msg.value).return_value = json.dumps(
            {"ticker_name": "AAPL"}
        ).encode()
        cast("MagicMock", msg.topic).return_value = kafka_settings.orders_create_topic

        return msg

    def test_initialization(
        self,
        order_processor: OrderProcessor,
        mock_deals_producer: MagicMock,
        create_order_service: Callable[[Session, DealsProducer], MagicMock],
        mock_logger: MagicMock,
    ) -> None:
        """Test OrderProcessor initialization."""
        assert order_processor.deals_producer is cast(
            "DealsProducer", mock_deals_producer
        )
        assert order_processor.create_order_service is create_order_service
        assert order_processor.logger is cast("logging.Logger", mock_logger)

    @pytest.mark.parametrize(
        ("msg_value", "error"),
        [(None, None), (b"value", True), (None, True)],
    )
    def test_process_message_invalid_msg(
        self,
        order_processor: OrderProcessor,
        mock_db: MagicMock,
        msg_value: bytes | None,
        error: bool | None,
    ) -> None:
        """Test processing invalid messages."""
        msg = MagicMock(spec=Message)
        cast("MagicMock", msg.value).return_value = msg_value
        cast("MagicMock", msg.error).return_value = error

        result = order_processor.process_message(cast("Message", msg), mock_db)

        assert result is False

    def test_process_message_create_order_success(
        self,
        order_processor: OrderProcessor,
        mock_db: MagicMock,
        mock_msg: MagicMock,
        mock_order_service: MagicMock,
    ) -> None:
        """Test successful create order message processing."""
        cast("MagicMock", mock_msg.topic).return_value = (
            kafka_settings.orders_create_topic
        )

        data = {
            "ticker_name": "AAPL",
            "order_type": "BUY",
            "price": 100,
            "quantity": 1,
            "bot_id": 1,
        }
        cast("MagicMock", mock_msg.value).return_value = json.dumps(data).encode()

        result = order_processor.process_message(cast("Message", mock_msg), mock_db)

        cast("MagicMock", mock_order_service.create_order).assert_called_once()
        cast("MagicMock", mock_db.commit).assert_called_once()
        assert result is True

    def test_process_message_remove_order_success(
        self,
        order_processor: OrderProcessor,
        mock_db: MagicMock,
        mock_msg: MagicMock,
        mock_order_service: MagicMock,
    ) -> None:
        """Test successful remove order message processing."""
        cast("MagicMock", mock_msg.topic).return_value = (
            kafka_settings.orders_remove_topic
        )

        data = {"ticker_name": "AAPL", "bot_id": 1}
        cast("MagicMock", mock_msg.value).return_value = json.dumps(data).encode()

        result = order_processor.process_message(cast("Message", mock_msg), mock_db)

        cast("MagicMock", mock_order_service.remove_order).assert_called_once()
        cast("MagicMock", mock_db.commit).assert_called_once()
        assert result is True

    def test_process_message_unknown_topic(
        self,
        order_processor: OrderProcessor,
        mock_db: MagicMock,
        mock_msg: MagicMock,
    ) -> None:
        """Test processing message with unknown topic."""
        cast("MagicMock", mock_msg.topic).return_value = "unknown_topic"

        result = order_processor.process_message(cast("Message", mock_msg), mock_db)

        assert result is False
        cast("MagicMock", order_processor.logger.error).assert_called_once()

    def test_process_message_exception_handling(
        self,
        order_processor: OrderProcessor,
        mock_db: MagicMock,
        mock_msg: MagicMock,
        mock_order_service: MagicMock,
    ) -> None:
        """Test exception handling during message processing."""
        cast("MagicMock", mock_msg.topic).return_value = (
            kafka_settings.orders_create_topic
        )

        data = {
            "ticker_name": "AAPL",
            "order_type": "BUY",
            "price": 100,
            "quantity": 1,
            "bot_id": 1,
        }
        cast("MagicMock", mock_msg.value).return_value = json.dumps(data).encode()

        cast("MagicMock", mock_order_service.create_order).side_effect = Exception(
            "fail"
        )

        result = order_processor.process_message(cast("Message", mock_msg), mock_db)

        assert result is False
        cast("MagicMock", mock_db.rollback).assert_called_once()
        cast("MagicMock", order_processor.logger.exception).assert_called_once()
