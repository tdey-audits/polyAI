"""Unit tests for trading_agent.clients."""

from __future__ import annotations

from typing import Any, Dict

import pytest

from trading_agent.clients import NormalizedMarket, normalize_kalshi, normalize_polymarket


@pytest.mark.unit
def test_normalize_polymarket(polymarket_sample_payload: Dict[str, Any]) -> None:
    normalized = normalize_polymarket(polymarket_sample_payload)

    assert isinstance(normalized, NormalizedMarket)
    assert normalized.exchange == "Polymarket"
    assert normalized.market_id == "POLYMARKET-EXAMPLE"
    assert normalized.event == "Will BTC trade above 50k by 2024-12-31?"
    assert 0.0 <= normalized.yes_price <= 1.0
    assert 0.0 <= normalized.no_price <= 1.0


@pytest.mark.unit
def test_normalize_kalshi(kalshi_sample_payload: Dict[str, Any]) -> None:
    normalized = normalize_kalshi(kalshi_sample_payload)

    assert isinstance(normalized, NormalizedMarket)
    assert normalized.exchange == "Kalshi"
    assert normalized.market_id == "KALSHI-EXAMPLE"
    assert normalized.event == "Will the Fed raise rates in December 2024?"
    assert 0.0 <= normalized.yes_price <= 1.0
    assert 0.0 <= normalized.no_price <= 1.0


@pytest.mark.unit
def test_normalized_market_midpoint() -> None:
    market = NormalizedMarket(
        exchange="Test",
        market_id="TEST-1",
        event="Test Event",
        yes_price=0.60,
        no_price=0.40,
        volume=100.0,
    )
    midpoint = market.midpoint
    assert 0.0 <= midpoint <= 1.0
