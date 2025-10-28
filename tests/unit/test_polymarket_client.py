"""Unit tests for trading_agent.polymarket_client."""

from __future__ import annotations

import pytest

from trading_agent.config import Settings
from trading_agent.polymarket_client import OrderResult, PolymarketClient


@pytest.mark.unit
def test_polymarket_client_initialization(mock_settings: Settings) -> None:
    """Verify client can be instantiated without crashing."""
    client = PolymarketClient(mock_settings)
    assert client is not None


@pytest.mark.unit
def test_fetch_market_snapshot_stub_data(mock_settings: Settings) -> None:
    """When no credentials are present, client should return stub data."""
    client = PolymarketClient(mock_settings)
    snapshot = client.fetch_market_snapshot("test-market-123")

    assert "market_id" in snapshot
    assert snapshot["market_id"] == "test-market-123"
    assert "last_price" in snapshot
    assert isinstance(snapshot["last_price"], (float, int))


@pytest.mark.unit
def test_submit_order_dry_run(mock_settings: Settings) -> None:
    """Order submission without a valid client should return SIMULATED status."""
    client = PolymarketClient(mock_settings)
    result = client.submit_order(
        market_id="test-market",
        outcome="YES",
        side="buy",
        size=1.0,
        price=0.45,
    )

    assert isinstance(result, OrderResult)
    assert result.status == "SIMULATED"
    assert result.market_id == "test-market"
    assert result.outcome == "YES"
    assert result.side == "buy"
    assert result.size == pytest.approx(1.0)
    assert result.price == pytest.approx(0.45)
