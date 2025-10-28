"""Execution planning utilities for arbitrage strategies."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, List

from .arbitrage import ArbitragePlan
from .config import Settings, get_logger

logger = get_logger(__name__)


@dataclass
class ExecutionOrder:
    """Represents an order to be executed on an exchange."""

    exchange: str
    market_id: str
    side: str
    price: float
    size: float


@dataclass
class ExecutionSummary:
    """Summary of a simulated execution."""

    plan: ArbitragePlan
    orders: List[ExecutionOrder]
    expected_profit: float


class ExecutionPlanner:
    """Plan and simulate execution for arbitrage strategies."""

    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        logger.info(
            "Initialized ExecutionPlanner with max_position=%.2f, max_notional_per_trade=%.2f",
            settings.max_position,
            settings.max_notional_per_trade,
        )

    def build_orders(self, plan: ArbitragePlan) -> ExecutionSummary:
        """Create a pair of offsetting orders to realize an arbitrage plan."""
        max_size = min(self.settings.max_position, self._size_from_notional(plan))
        if max_size <= 0:
            raise ValueError("Unable to size orders within provided limits")

        buy_side = "buy" if plan.action == "buy-low-sell-high" else "sell"
        sell_side = "sell" if buy_side == "buy" else "buy"

        price = plan.expected_profit / (2 * max_size)
        price = max(min(price, 0.99), 0.01)

        order_a = ExecutionOrder(
            exchange="exchange-a",
            market_id=plan.market_a_id,
            side=buy_side,
            price=price,
            size=max_size,
        )
        order_b = ExecutionOrder(
            exchange="exchange-b",
            market_id=plan.market_b_id,
            side=sell_side,
            price=price,
            size=max_size,
        )

        return ExecutionSummary(plan=plan, orders=[order_a, order_b], expected_profit=plan.expected_profit)

    def simulate(self, plans: Iterable[ArbitragePlan]) -> List[ExecutionSummary]:
        """Simulate execution for a series of arbitrage plans."""
        summaries: List[ExecutionSummary] = []

        for plan in plans:
            try:
                summary = self.build_orders(plan)
            except ValueError as exc:  # pragma: no cover - defensive guard
                logger.warning("Skipping plan due to sizing error: %s", exc)
                continue

            summaries.append(summary)

        logger.info("Built %d execution summaries", len(summaries))
        return summaries

    def _size_from_notional(self, plan: ArbitragePlan) -> float:
        return self.settings.max_notional_per_trade / max(plan.expected_profit, 1.0)


__all__ = ["ExecutionPlanner", "ExecutionOrder", "ExecutionSummary"]
