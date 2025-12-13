from unittest.mock import MagicMock, patch

import pytest
from sqlalchemy.orm import Session

from common.models.deals import DealResponse
from trading_bots.common.infrastructure.adapters.price import PriceAdapter
from trading_bots.common.infrastructure.db_models.orders import OrderType
from trading_bots.common.services.order import OrderService
from trading_bots.common.services.portfolio import PortfolioService
from trading_bots.common.settings.bot import bot_main_settings


class TestPortfolioService:
    """Unit tests for PortfolioService."""

    @pytest.fixture
    def mock_logger(self) -> MagicMock:
        """Provide a mocked logger for testing."""
        return MagicMock()

    @pytest.fixture
    def mock_order_service(self) -> OrderService:
        """Provide a mocked OrderService for testing."""
        return MagicMock(spec=OrderService, bot_id=1)

    @pytest.fixture
    def mock_price_adapter(self) -> PriceAdapter:
        """Provide a mocked PriceAdapter for testing."""
        return MagicMock(spec=PriceAdapter)

    @pytest.fixture
    def portfolio_service(
        self,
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
    def mock_db(self) -> Session:
        """Provide a mocked database session."""
        return MagicMock(spec=Session)

    @pytest.fixture
    def sample_deal_buy(self) -> DealResponse:
        """Provide a sample DealResponse for buy scenario."""
        return DealResponse(
            ticker_name="AAPL",
            price=100.0,
            quantity=5,
            seller_bot_id=2,
            buyer_bot_id=1,
            created_at="2025-12-13T00:00:00Z",
        )

    @pytest.fixture
    def sample_deal_sell(self) -> DealResponse:
        """Provide a sample DealResponse for sell scenario."""
        return DealResponse(
            ticker_name="AAPL",
            price=100.0,
            quantity=5,
            seller_bot_id=1,
            buyer_bot_id=2,
            created_at="2025-12-13T00:00:00Z",
        )

    def test_process_deal_buy(
        self,
        portfolio_service: PortfolioService,
        sample_deal_buy: DealResponse,
        mock_db: Session,
    ) -> None:
        """Test process_deal method for buy scenario."""
        portfolio_service._process_buy_deal = MagicMock()
        portfolio_service._process_sell_deal = MagicMock()
        portfolio_service.deal_counter = 0

        # Test when bot is buyer
        portfolio_service.process_deal(sample_deal_buy, mock_db)
        portfolio_service._process_buy_deal.assert_called_once_with(
            sample_deal_buy, mock_db
        )
        portfolio_service._process_sell_deal.assert_not_called()
        assert portfolio_service.deal_counter == 1

    def test_process_deal_sell(
        self,
        portfolio_service: PortfolioService,
        sample_deal_sell: DealResponse,
        mock_db: Session,
    ) -> None:
        """Test process_deal method for sell scenario."""
        portfolio_service._process_buy_deal = MagicMock()
        portfolio_service._process_sell_deal = MagicMock()
        portfolio_service.deal_counter = 0

        # Test when bot is seller
        portfolio_service.process_deal(sample_deal_sell, mock_db)
        portfolio_service._process_sell_deal.assert_called_once_with(
            sample_deal_sell, mock_db
        )
        portfolio_service._process_buy_deal.assert_not_called()
        assert portfolio_service.deal_counter == 1

    @patch("trading_bots.common.services.portfolio.TickerAdapter")
    @patch("trading_bots.common.services.portfolio.OrderAdapter")
    def test_process_buy_deal(
        self,
        mock_order_adapter_class: MagicMock,
        mock_ticker_adapter_class: MagicMock,
        portfolio_service: PortfolioService,
        sample_deal_buy: DealResponse,
        mock_db: Session,
        mock_logger: MagicMock,
    ) -> None:
        """Test _process_buy_deal method."""
        # Setup mocks
        mock_ticker_instance = MagicMock()
        mock_ticker_adapter_class.return_value = mock_ticker_instance

        mock_order_instance = MagicMock()
        order_db_mock = MagicMock(quantity=10)
        mock_order_instance.get_order.return_value = order_db_mock
        mock_order_adapter_class.return_value = mock_order_instance

        initial_money = portfolio_service.money
        portfolio_service._process_buy_deal(sample_deal_buy, mock_db)

        # Verify money was subtracted
        expected_money = initial_money - (
            sample_deal_buy.price * sample_deal_buy.quantity
        )
        assert portfolio_service.money == expected_money

        # Verify tickers were added
        mock_ticker_instance.add_tickers.assert_called_once_with("AAPL", 5)

        # Verify order quantity was updated
        mock_order_instance.update_order_quantity.assert_called_once_with(
            order_db_mock,
            5,  # 10 - 5
        )

        # Verify logging was called
        mock_logger.info.assert_called()

    @patch("trading_bots.common.services.portfolio.TickerAdapter")
    @patch("trading_bots.common.services.portfolio.OrderAdapter")
    def test_process_sell_deal(
        self,
        mock_order_adapter_class: MagicMock,
        mock_ticker_adapter_class: MagicMock,
        portfolio_service: PortfolioService,
        sample_deal_sell: DealResponse,
        mock_db: Session,
        mock_logger: MagicMock,
    ) -> None:
        """Test _process_sell_deal method."""
        # Setup mocks
        mock_ticker_instance = MagicMock()
        mock_ticker_adapter_class.return_value = mock_ticker_instance

        mock_order_instance = MagicMock()
        order_db_mock = MagicMock(quantity=10)
        mock_order_instance.get_order.return_value = order_db_mock
        mock_order_adapter_class.return_value = mock_order_instance

        initial_money = portfolio_service.money
        portfolio_service._process_sell_deal(sample_deal_sell, mock_db)

        # Verify money was added
        expected_money = initial_money + (
            sample_deal_sell.price * sample_deal_sell.quantity
        )
        assert portfolio_service.money == expected_money

        # Verify tickers were taken
        mock_ticker_instance.take_tickers.assert_called_once_with("AAPL", 5)

        # Verify order quantity was updated
        mock_order_instance.update_order_quantity.assert_called_once_with(
            order_db_mock,
            5,  # 10 - 5
        )

        # Verify logging was called
        mock_logger.info.assert_called()

    def test_create_buy_order_position(
        self,
        portfolio_service: PortfolioService,
    ) -> None:
        """Test create_buy_order_position method."""
        # Mock price adapter
        mock_price = 50.0
        portfolio_service.price_adapter.get_current_price.return_value = mock_price

        pos = portfolio_service.create_buy_order_position("AAPL")

        # Verify calculations
        expected_price = mock_price * bot_main_settings.buy_price_coef
        expected_quantity = min(
            int(portfolio_service.money // expected_price),
            bot_main_settings.max_buy_quantity,
        )

        assert pos.price == expected_price
        assert pos.quantity == expected_quantity

    @patch("trading_bots.common.services.portfolio.TickerAdapter")
    def test_create_sell_order_position(
        self,
        mock_ticker_adapter_class: MagicMock,
        portfolio_service: PortfolioService,
        mock_db: Session,
    ) -> None:
        """Test create_sell_order_position method."""
        # Setup mocks
        mock_price = 50.0
        portfolio_service.price_adapter.get_current_price.return_value = mock_price

        mock_ticker_instance = MagicMock()
        ticker_mock = MagicMock(ticker_name="AAPL", quantity=10)
        mock_ticker_instance.get_ticker.return_value = ticker_mock
        mock_ticker_adapter_class.return_value = mock_ticker_instance

        pos = portfolio_service.create_sell_order_position("AAPL", mock_db)

        # Verify calculations
        expected_price = mock_price * bot_main_settings.sell_price_coef
        assert pos.price == expected_price
        assert pos.quantity == ticker_mock.quantity

    @patch("trading_bots.common.services.portfolio.OrderAdapter")
    def test_check_unbalanced_orders(
        self,
        mock_order_adapter_class: MagicMock,
        portfolio_service: PortfolioService,
        mock_db: Session,
    ) -> None:
        """Test _check_unbalanced_orders method."""
        # Setup mocks
        mock_order_instance = MagicMock()
        mock_order_adapter_class.return_value = mock_order_instance

        # Create a mock order that requires more money than available
        order_mock = MagicMock()
        order_mock.order_type = OrderType.BUY
        order_mock.price = 100.0
        order_mock.quantity = 10
        order_mock.ticker_name = "AAPL"
        order_mock.exchange_order_id = "order_123"

        # Set portfolio money less than order cost
        portfolio_service.money = 500.0  # Order cost would be 100 * 10 = 1000
        mock_order_instance.get_all_orders.return_value = [order_mock]

        portfolio_service._check_unbalanced_orders(mock_db)

        # Verify order removal and creation
        portfolio_service.order_service.remove_order.assert_called_once_with(
            "AAPL", mock_db
        )
        portfolio_service.order_service.create_order.assert_called_once()

    @patch("trading_bots.common.services.portfolio.TickerAdapter")
    def test_log_portfolio_status(
        self,
        mock_ticker_adapter_class: MagicMock,
        portfolio_service: PortfolioService,
        mock_db: Session,
        mock_logger: MagicMock,
    ) -> None:
        """Test log_portfolio_status method."""
        # Setup mocks
        mock_ticker_instance = MagicMock()
        mock_ticker_adapter_class.return_value = mock_ticker_instance

        # Mock tickers in portfolio
        ticker_mock1 = MagicMock(ticker_name="AAPL", quantity=5)
        ticker_mock2 = MagicMock(ticker_name="GOOGL", quantity=3)
        mock_ticker_instance.get_all_tickers.return_value = [ticker_mock1, ticker_mock2]

        # Mock prices
        portfolio_service.price_adapter.get_current_price.side_effect = [150.0, 200.0]

        # Set initial money
        portfolio_service.money = 1000.0
        bot_main_settings.initial_money = 2000.0

        portfolio_service.log_portfolio_status(mock_db)

        # Calculate expected values
        portfolio_value = 1000.0 + 750.0 + 600.0  # 2350
        profit = portfolio_value - 2000.0  # 350

        # Verify logging
        mock_logger.info.assert_called_once()
        log_message = mock_logger.info.call_args[0][0]
        assert f"Cash=${1000.0:.2f}" in log_message
        assert f"Profit=${profit:.2f}" in log_message
        assert f"Total=${portfolio_value:.2f}" in log_message

    def test_deal_counter_increment(
        self,
        portfolio_service: PortfolioService,
        sample_deal_buy: DealResponse,
        mock_db: Session,
    ) -> None:
        """Test that deal counter increments correctly."""
        portfolio_service._process_buy_deal = MagicMock()
        portfolio_service._process_sell_deal = MagicMock()
        portfolio_service.log_portfolio_status = MagicMock()

        # Set counter to trigger logging
        portfolio_service.deal_counter = (
            bot_main_settings.portfolio_statistics_interval - 1
        )

        portfolio_service.process_deal(sample_deal_buy, mock_db)

        assert (
            portfolio_service.deal_counter
            == bot_main_settings.portfolio_statistics_interval
        )
        portfolio_service.log_portfolio_status.assert_called_once_with(mock_db)

    def test_update_order_quantity_no_order(
        self,
        portfolio_service: PortfolioService,
        sample_deal_buy: DealResponse,
        mock_db: Session,
    ) -> None:
        """Test _update_order_quantity when no order exists."""
        with patch(
            "trading_bots.common.services.portfolio.OrderAdapter"
        ) as mock_adapter_class:
            mock_adapter = MagicMock()
            mock_adapter.get_order.return_value = None
            mock_adapter_class.return_value = mock_adapter

            portfolio_service._update_order_quantity(sample_deal_buy, mock_db)

            mock_adapter.update_order_quantity.assert_not_called()

    def test_initialization(
        self,
        mock_order_service: OrderService,
        mock_price_adapter: PriceAdapter,
        mock_logger: MagicMock,
    ) -> None:
        """Test PortfolioService initialization."""
        service = PortfolioService(
            order_service=mock_order_service,
            price_adapter=mock_price_adapter,
            logger=mock_logger,
        )

        assert service.money == bot_main_settings.initial_money
        assert service.bot_id == mock_order_service.bot_id
        assert service.order_service == mock_order_service
        assert service.price_adapter == mock_price_adapter
        assert service.logger == mock_logger
        assert service.deal_counter == 0
