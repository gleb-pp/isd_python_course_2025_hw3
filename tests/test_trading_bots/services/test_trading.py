from unittest.mock import MagicMock

import pytest
from sqlalchemy.orm import Session

from common.models.deals import DealResponse
from trading_bots.common.services.portfolio import PortfolioService
from trading_bots.common.services.trading import TradingService


class DummyTradingService(TradingService):
    """Concrete implementation for testing abstract methods."""

    def update_ticker_info(self, _deal_model: DealResponse) -> None:
        """Implement the update_ticker_info."""
        self.called_update = True

    def analyze_ticker(self, _ticker_name: str, _db_conn: Session) -> None:
        """Implement the analyze_ticker."""
        self.called_analyze = True


class TestTradingService:
    """Unit tests for TradingService."""

    @pytest.fixture
    def mock_portfolio_service(self) -> PortfolioService:
        """Provide a mocked PortfolioService for testing."""
        ps = MagicMock(spec=PortfolioService)
        ps.order_service = MagicMock()
        ps.price_adapter = MagicMock()
        return ps

    @pytest.fixture
    def trading_service(
        self,
        mock_portfolio_service: PortfolioService,
    ) -> DummyTradingService:
        """Provide an instance of DummyTradingService for testing."""
        return DummyTradingService(portfolio_service=mock_portfolio_service)

    @pytest.fixture
    def sample_deal(self) -> DealResponse:
        """Provide a sample DealResponse for testing."""
        return DealResponse(
            ticker_name="AAPL",
            price=100.0,
            quantity=5,
            seller_bot_id=2,
            buyer_bot_id=1,
            created_at="2025-12-13T00:00:00Z",
        )

    def test_initialization(
        self,
        trading_service: DummyTradingService,
        mock_portfolio_service: PortfolioService,
    ) -> None:
        """Test that TradingService initializes correctly with dependencies."""
        assert trading_service.order_service == mock_portfolio_service.order_service
        assert trading_service.portfolio_service == mock_portfolio_service
        assert trading_service.price_adapter == mock_portfolio_service.price_adapter
        assert trading_service.logger is not None

    def test_update_ticker_info_called(
        self, trading_service: DummyTradingService, sample_deal: DealResponse
    ) -> None:
        """Test that update_ticker_info method is called correctly."""
        trading_service.called_update = False
        trading_service.update_ticker_info(sample_deal)
        assert trading_service.called_update is True

    def test_analyze_ticker_called(self, trading_service: DummyTradingService) -> None:
        """Test that analyze_ticker method is called correctly."""
        trading_service.called_analyze = False
        trading_service.analyze_ticker("AAPL", MagicMock(spec=Session))
        assert trading_service.called_analyze is True

    def test_abstract_methods_cannot_instantiate(
        self,
        mock_portfolio_service: PortfolioService,
    ) -> None:
        """Ensure that TradingService cannot be instantiated directly."""
        with pytest.raises(TypeError):
            TradingService(mock_portfolio_service)
