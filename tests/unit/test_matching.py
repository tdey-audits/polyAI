"""Unit tests for trading_agent.matching."""

from __future__ import annotations

import pytest

from trading_agent.matching import MarketOpportunity, MatchingEngine


@pytest.mark.unit
def test_matching_engine_identifies_spread() -> None:
    engine = MatchingEngine(min_spread=0.05, min_confidence=0.5)
    markets = {
        "market-1": {"last_price": 0.40},
        "market-2": {"last_price": 0.48},
        "market-3": {"last_price": 0.60},
    }

    opportunities = engine.find_opportunities(markets)

    assert opportunities
    assert all(isinstance(opportunity, MarketOpportunity) for opportunity in opportunities)
    # Ensure spread meets threshold
    assert all(opportunity.spread >= 0.05 for opportunity in opportunities)


@pytest.mark.unit
def test_matching_engine_filters_low_spread() -> None:
    engine = MatchingEngine(min_spread=0.1, min_confidence=0.0)
    markets = {
        "market-1": {"last_price": 0.50},
        "market-2": {"last_price": 0.55},
    }

    opportunities = engine.find_opportunities(markets)
    assert opportunities == []
