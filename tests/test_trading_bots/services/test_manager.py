from datetime import UTC, datetime
from typing import cast
from unittest.mock import MagicMock

import pytest
from sqlalchemy.orm import Session

from common.models.deals import DealResponse
from trading_bots.common.services.manager import DealService
from trading_bots.common.services.portfolio import PortfolioService
from trading_bots.common.services.trading import TradingService


class TestDealService:
    """Unit tests for DealService."""

    @pytest.fixture
    def mock_portfolio_service(self) -> PortfolioService:
        """Mock PortfolioService."""
        service = cast("MagicMock", MagicMock(spec=PortfolioService))
        service.bot_id = 1
        return service

    @pytest.fixture
    def mock_trading_service(self) -> TradingService:
        """Mock TradingService."""
        return cast("MagicMock", MagicMock(spec=TradingService))

    @pytest.fixture
    def deal_service(
        self,
        mock_portfolio_service: PortfolioService,
        mock_trading_service: TradingService,
    ) -> DealService:
        """Return DealService instance with mocked dependencies."""
        return DealService(
            portfolio_service=mock_portfolio_service,
            trading_service=mock_trading_service,
        )

    @pytest.fixture
    def mock_db(self) -> Session:
        """Mock database session."""
        return cast("MagicMock", MagicMock(spec=Session))

    @pytest.fixture
    def sample_deal(self) -> DealResponse:
        """Return a sample DealResponse."""
        return DealResponse(
            ticker_name="AAPL",
            price=100.0,
            quantity=5,
            seller_bot_id=2,
            buyer_bot_id=1,
            created_at=datetime.now(UTC),
        )

    def test_process_deal_with_bot_as_buyer(
        self,
        deal_service: DealService,
        sample_deal: DealResponse,
        mock_db: Session,
        mock_portfolio_service: PortfolioService,
        mock_trading_service: TradingService,
    ) -> None:
        """Test that portfolio_service is called when bot is buyer."""
        deal_service.process_deal(sample_deal, mock_db)

        cast("MagicMock", mock_portfolio_service.process_deal).assert_called_once_with(
            sample_deal, mock_db
        )
        cast(
            "MagicMock", mock_trading_service.update_ticker_info
        ).assert_called_once_with(sample_deal)
        cast("MagicMock", mock_trading_service.analyze_ticker).assert_called_once_with(
            sample_deal.ticker_name, mock_db
        )

    def test_process_deal_with_bot_as_seller(
        self,
        deal_service: DealService,
        sample_deal: DealResponse,
        mock_db: Session,
        mock_portfolio_service: PortfolioService,
        mock_trading_service: TradingService,
    ) -> None:
        """Test that portfolio_service is called when bot is seller."""
        sample_deal.buyer_bot_id = 2
        sample_deal.seller_bot_id = 1

        deal_service.process_deal(sample_deal, mock_db)

        cast("MagicMock", mock_portfolio_service.process_deal).assert_called_once_with(
            sample_deal, mock_db
        )
        cast(
            "MagicMock", mock_trading_service.update_ticker_info
        ).assert_called_once_with(sample_deal)
        cast("MagicMock", mock_trading_service.analyze_ticker).assert_called_once_with(
            sample_deal.ticker_name, mock_db
        )

    def test_process_deal_without_bot_involved(
        self,
        deal_service: DealService,
        sample_deal: DealResponse,
        mock_db: Session,
        mock_portfolio_service: PortfolioService,
        mock_trading_service: TradingService,
    ) -> None:
        """Test that portfolio_service is NOT called if bot is not involved."""
        sample_deal.buyer_bot_id = 2
        sample_deal.seller_bot_id = 3

        deal_service.process_deal(sample_deal, mock_db)

        cast("MagicMock", mock_portfolio_service.process_deal).assert_not_called()
        cast(
            "MagicMock", mock_trading_service.update_ticker_info
        ).assert_called_once_with(sample_deal)
        cast("MagicMock", mock_trading_service.analyze_ticker).assert_called_once_with(
            sample_deal.ticker_name, mock_db
        )
