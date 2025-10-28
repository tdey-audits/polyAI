"""Arbitrage analysis for matched market opportunities."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, List

from .config import get_logger
from .matching import MarketOpportunity

logger = get_logger(__name__)


@dataclass
class ArbitragePlan:
    """Represents an arbitrage strategy derived from a market opportunity."""

    market_a_id: str
    market_b_id: str
    action: str
    expected_profit: float
    allocation: float


class ArbitrageAnalyzer:
    """Analyzes matched market opportunities for arbitrage potential."""

    def __init__(self, min_expected_profit: float = 1.0) -> None:
        self.min_expected_profit = min_expected_profit
        logger.info("Initialized ArbitrageAnalyzer with min_expected_profit=%.2f", min_expected_profit)

    def build_plans(self, opportunities: Iterable[MarketOpportunity]) -> List[ArbitragePlan]:
        """Generate arbitrage plans based on opportunities."""
        plans: List[ArbitragePlan] = []

        for opportunity in opportunities:
            if opportunity.estimated_profit < self.min_expected_profit:
                continue

            action = "buy-low-sell-high" if opportunity.market_a_price < opportunity.market_b_price else "sell-high-buy-low"
            allocation = min(opportunity.estimated_profit, 100.0)

            plans.append(
                ArbitragePlan(
                    market_a_id=opportunity.market_a_id,
                    market_b_id=opportunity.market_b_id,
                    action=action,
                    expected_profit=opportunity.estimated_profit,
                    allocation=allocation,
                )
            )

        logger.info("Generated %d arbitrage plans", len(plans))
        return plans


__all__ = ["ArbitrageAnalyzer", "ArbitragePlan"]
