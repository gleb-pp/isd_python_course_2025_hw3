from datetime import UTC, datetime
from unittest.mock import MagicMock, patch

import pytest
from sqlalchemy.orm import Session

from common.models.deals import DealResponse
from trading_bots.common.infrastructure.adapters.price import PriceAdapter
from trading_bots.common.services.order import OrderService
from trading_bots.common.services.portfolio import PortfolioService
from trading_bots.common.settings.bot import bot_main_settings


@pytest.fixture
def mock_logger() -> MagicMock:
    """Provide a mocked logger for testing."""
    return MagicMock()


@pytest.fixture
def mock_order_service() -> OrderService:
    """Provide a mocked OrderService for testing."""
    return MagicMock(spec=OrderService, bot_id=1)


@pytest.fixture
def mock_price_adapter() -> PriceAdapter:
    """Provide a mocked PriceAdapter for testing."""
    return MagicMock(spec=PriceAdapter)


@pytest.fixture
def mock_db() -> Session:
    """Provide a mocked database session."""
    return MagicMock(spec=Session)


@pytest.fixture
def portfolio_service(
    mock_order_service: OrderService,
    mock_price_adapter: PriceAdapter,
    mock_logger: MagicMock,
) -> PortfolioService:
    """Provide an instance of PortfolioService for testing."""
    return PortfolioService(
        order_service=mock_order_service,
        price_adapter=mock_price_adapter,
        logger=mock_logger,
    )


@pytest.fixture
def sample_deal_buy() -> DealResponse:
    """Provide a sample DealResponse for buy scenario."""
    return DealResponse(
        ticker_name="AAPL",
        price=100.0,
        quantity=5,
        seller_bot_id=2,
        buyer_bot_id=1,
        created_at=datetime(2025, 12, 13, tzinfo=UTC),
    )


@pytest.fixture
def sample_deal_sell() -> DealResponse:
    """Provide a sample DealResponse for sell scenario."""
    return DealResponse(
        ticker_name="AAPL",
        price=100.0,
        quantity=5,
        seller_bot_id=1,
        buyer_bot_id=2,
        created_at=datetime(2025, 12, 13, tzinfo=UTC),
    )


def test_process_deal_buy(
    portfolio_service: PortfolioService,
    sample_deal_buy: DealResponse,
    mock_db: Session,
) -> None:
    """Test process_deal method for buy scenario."""
    with (
        patch.object(portfolio_service, "_process_buy_deal") as mock_buy,
        patch.object(portfolio_service, "_process_sell_deal") as mock_sell,
    ):
        portfolio_service.deal_counter = 0
        portfolio_service.process_deal(sample_deal_buy, mock_db)
        mock_buy.assert_called_once_with(sample_deal_buy, mock_db)
        mock_sell.assert_not_called()
        assert portfolio_service.deal_counter == 1


def test_process_deal_sell(
    portfolio_service: PortfolioService,
    sample_deal_sell: DealResponse,
    mock_db: Session,
) -> None:
    """Test process_deal method for sell scenario."""
    with (
        patch.object(portfolio_service, "_process_buy_deal") as mock_buy,
        patch.object(portfolio_service, "_process_sell_deal") as mock_sell,
    ):
        portfolio_service.deal_counter = 0
        portfolio_service.process_deal(sample_deal_sell, mock_db)
        mock_sell.assert_called_once_with(sample_deal_sell, mock_db)
        mock_buy.assert_not_called()
        assert portfolio_service.deal_counter == 1


@patch("trading_bots.common.services.portfolio.TickerAdapter")
@patch("trading_bots.common.services.portfolio.OrderAdapter")
def test_process_buy_deal(
    mock_order_adapter_class: MagicMock,
    mock_ticker_adapter_class: MagicMock,
    portfolio_service: PortfolioService,
    sample_deal_buy: DealResponse,
    mock_db: Session,
) -> None:
    """Test _process_buy_deal method."""
    mock_ticker_instance = MagicMock()
    mock_ticker_adapter_class.return_value = mock_ticker_instance

    mock_order_instance = MagicMock()
    order_db_mock = MagicMock(quantity=10)
    mock_order_instance.get_order.return_value = order_db_mock
    mock_order_adapter_class.return_value = mock_order_instance

    initial_money = portfolio_service.money
    portfolio_service._process_buy_deal(sample_deal_buy, mock_db)

    expected_money = initial_money - (sample_deal_buy.price * sample_deal_buy.quantity)
    assert portfolio_service.money == expected_money
    mock_ticker_instance.add_tickers.assert_called_once_with("AAPL", 5)
    mock_order_instance.update_order_quantity.assert_called_once_with(order_db_mock, 5)


@patch("trading_bots.common.services.portfolio.TickerAdapter")
@patch("trading_bots.common.services.portfolio.OrderAdapter")
def test_process_sell_deal(
    mock_order_adapter_class: MagicMock,
    mock_ticker_adapter_class: MagicMock,
    portfolio_service: PortfolioService,
    sample_deal_sell: DealResponse,
    mock_db: Session,
) -> None:
    """Test _process_sell_deal method."""
    mock_ticker_instance = MagicMock()
    mock_ticker_adapter_class.return_value = mock_ticker_instance

    mock_order_instance = MagicMock()
    order_db_mock = MagicMock(quantity=10)
    mock_order_instance.get_order.return_value = order_db_mock
    mock_order_adapter_class.return_value = mock_order_instance

    initial_money = portfolio_service.money
    portfolio_service._process_sell_deal(sample_deal_sell, mock_db)

    expected_money = initial_money + (
        sample_deal_sell.price * sample_deal_sell.quantity
    )
    assert portfolio_service.money == expected_money
    mock_ticker_instance.take_tickers.assert_called_once_with("AAPL", 5)
    mock_order_instance.update_order_quantity.assert_called_once_with(order_db_mock, 5)


def test_create_buy_order_position(portfolio_service: PortfolioService) -> None:
    """Test create_buy_order_position method."""
    mock_price = 50.0
    with patch.object(
        portfolio_service.price_adapter, "get_current_price", return_value=mock_price
    ):
        pos = portfolio_service.create_buy_order_position("AAPL")
        expected_price = mock_price * bot_main_settings.buy_price_coef
        expected_quantity = min(
            int(portfolio_service.money // expected_price),
            bot_main_settings.max_buy_quantity,
        )
        assert pos.price == expected_price
        assert pos.quantity == expected_quantity


@patch("trading_bots.common.services.portfolio.TickerAdapter")
def test_create_sell_order_position(
    mock_ticker_adapter_class: MagicMock,
    portfolio_service: PortfolioService,
    mock_db: Session,
) -> None:
    """Test create_sell_order_position method."""
    mock_price = 50.0
    with patch.object(
        portfolio_service.price_adapter, "get_current_price", return_value=mock_price
    ):
        mock_ticker_instance = MagicMock()
        ticker_mock = MagicMock(ticker_name="AAPL", quantity=10)
        mock_ticker_instance.get_ticker.return_value = ticker_mock
        mock_ticker_adapter_class.return_value = mock_ticker_instance

        pos = portfolio_service.create_sell_order_position("AAPL", mock_db)
        expected_price = mock_price * bot_main_settings.sell_price_coef
        assert pos.price == expected_price
        assert pos.quantity == ticker_mock.quantity
