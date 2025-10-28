"""Unit tests for trading_agent.ai_agent."""

from __future__ import annotations

import pytest

from trading_agent.ai_agent import Action, AIAgent, TradingDecision
from trading_agent.config import Settings


@pytest.mark.unit
def test_ai_agent_mock_decision_buy(mock_settings: Settings) -> None:
    agent = AIAgent(mock_settings)
    market_data = {"last_price": 0.40}

    decision = agent.get_decision(market_data)

    assert isinstance(decision, TradingDecision)
    assert decision.action == Action.BUY
    assert decision.size > 0
    assert decision.confidence > 0


@pytest.mark.unit
def test_ai_agent_mock_decision_sell(mock_settings: Settings) -> None:
    agent = AIAgent(mock_settings)
    market_data = {"last_price": 0.60}

    decision = agent.get_decision(market_data)

    assert decision.action == Action.SELL
    assert decision.size > 0
    assert decision.confidence > 0


@pytest.mark.unit
def test_ai_agent_mock_decision_hold(mock_settings: Settings) -> None:
    agent = AIAgent(mock_settings)
    market_data = {"last_price": 0.50}

    decision = agent.get_decision(market_data)

    assert decision.action == Action.HOLD
    assert decision.size == pytest.approx(0.0)
    assert decision.confidence > 0
