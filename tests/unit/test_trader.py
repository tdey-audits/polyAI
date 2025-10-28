"""Unit tests for trading_agent.trader."""

from __future__ import annotations

from typing import Any, Dict, Optional

import pytest

from trading_agent.ai_agent import Action, TradingDecision
from trading_agent.polymarket_client import OrderResult
from trading_agent.trader import TradeContext, Trader


class DummyAgent:
    def __init__(self, decision: TradingDecision) -> None:
        self._decision = decision

    def get_decision(self, market_data: Dict[str, Any]) -> TradingDecision:  # noqa: D401 - simple wrapper
        return self._decision


class DummyClient:
    def __init__(self, snapshot: Dict[str, Any], result: Optional[OrderResult] = None) -> None:
        self._snapshot = snapshot
        self._result = result or OrderResult(
            market_id=snapshot["market_id"],
            outcome="",
            side="buy",
            size=0.1,
            price=0.5,
            status="SIMULATED",
        )

    def fetch_market_snapshot(self, market_id: str) -> Dict[str, Any]:  # noqa: D401 - simple wrapper
        return self._snapshot

    def submit_order(
        self,
        *,
        market_id: str,
        outcome: str,
        side: str,
        size: float,
        price: float | None = None,
    ) -> OrderResult:
        return self._result


@pytest.mark.unit
def test_trader_run_cycle_hold(mock_settings) -> None:
    snapshot = {"market_id": "test", "last_price": 0.5}
    agent = DummyAgent(
        TradingDecision(
            action=Action.HOLD,
            size=0.0,
            price=None,
            confidence=0.8,
            reasoning="hold",
        )
    )
    client = DummyClient(snapshot)

    trader = Trader(settings=mock_settings, client=client, agent=agent)
    context = trader.run_cycle()

    assert isinstance(context, TradeContext)
    assert context.execution_result is None


@pytest.mark.unit
def test_trader_run_cycle_executes(mock_settings) -> None:
    snapshot = {"market_id": "test", "last_price": 0.4}
    agent = DummyAgent(
        TradingDecision(
            action=Action.BUY,
            size=0.1,
            price=0.4,
            confidence=0.9,
            reasoning="buy",
        )
    )
    client = DummyClient(snapshot)

    trader = Trader(settings=mock_settings, client=client, agent=agent)
    context = trader.run_cycle()

    assert context.execution_result is not None
    assert context.execution_result.status == "SIMULATED"
