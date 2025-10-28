"""Unit tests for trading_agent.execution."""

from __future__ import annotations

import pytest

from trading_agent.arbitrage import ArbitragePlan
from trading_agent.config import Settings
from trading_agent.execution import ExecutionOrder, ExecutionPlanner, ExecutionSummary


@pytest.mark.unit
def test_execution_planner_builds_orders(mock_settings: Settings) -> None:
    planner = ExecutionPlanner(mock_settings)
    plan = ArbitragePlan(
        market_a_id="market-a",
        market_b_id="market-b",
        action="buy-low-sell-high",
        expected_profit=10.0,
        allocation=50.0,
    )

    summary = planner.build_orders(plan)

    assert isinstance(summary, ExecutionSummary)
    assert len(summary.orders) == 2
    assert all(isinstance(order, ExecutionOrder) for order in summary.orders)
    assert summary.expected_profit == pytest.approx(10.0)


@pytest.mark.unit
def test_execution_planner_simulate_multiple_plans(mock_settings: Settings) -> None:
    planner = ExecutionPlanner(mock_settings)
    plans = [
        ArbitragePlan(
            market_a_id=f"market-a-{i}",
            market_b_id=f"market-b-{i}",
            action="buy-low-sell-high",
            expected_profit=5.0 + i,
            allocation=20.0,
        )
        for i in range(3)
    ]

    summaries = planner.simulate(plans)
    assert len(summaries) == 3
