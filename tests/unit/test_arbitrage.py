"""Unit tests for trading_agent.arbitrage."""

from __future__ import annotations

import pytest

from trading_agent.arbitrage import ArbitrageAnalyzer, ArbitragePlan
from trading_agent.matching import MarketOpportunity


@pytest.mark.unit
def test_arbitrage_analyzer_generates_plans() -> None:
    analyzer = ArbitrageAnalyzer(min_expected_profit=0.5)
    opportunities = [
        MarketOpportunity(
            market_a_id="market-a",
            market_b_id="market-b",
            market_a_price=0.40,
            market_b_price=0.50,
            spread=0.10,
            confidence=0.85,
            estimated_profit=10.0,
        ),
    ]

    plans = analyzer.build_plans(opportunities)

    assert len(plans) == 1
    assert isinstance(plans[0], ArbitragePlan)
    assert plans[0].expected_profit == pytest.approx(10.0)


@pytest.mark.unit
def test_arbitrage_analyzer_filters_low_profit() -> None:
    analyzer = ArbitrageAnalyzer(min_expected_profit=20.0)
    opportunities = [
        MarketOpportunity(
            market_a_id="market-a",
            market_b_id="market-b",
            market_a_price=0.40,
            market_b_price=0.45,
            spread=0.05,
            confidence=0.7,
            estimated_profit=5.0,
        ),
    ]

    plans = analyzer.build_plans(opportunities)

    assert plans == []
