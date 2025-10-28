"""Market matching engine for cross-market arbitrage opportunities."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional

from .config import get_logger

logger = get_logger(__name__)


@dataclass
class MarketOpportunity:
    """Represents a matched opportunity across markets."""

    market_a_id: str
    market_b_id: str
    market_a_price: float
    market_b_price: float
    spread: float
    confidence: float
    estimated_profit: float


class MatchingEngine:
    """Matches markets and identifies trading opportunities."""

    def __init__(self, min_spread: float = 0.02, min_confidence: float = 0.7) -> None:
        self.min_spread = min_spread
        self.min_confidence = min_confidence
        logger.info(
            "Initialized MatchingEngine with min_spread=%.4f, min_confidence=%.2f",
            min_spread,
            min_confidence,
        )

    def find_opportunities(
        self,
        markets: Dict[str, Dict],
    ) -> List[MarketOpportunity]:
        """Find arbitrage opportunities across provided markets."""
        opportunities = []
        market_ids = list(markets.keys())

        for i, market_a_id in enumerate(market_ids):
            for market_b_id in market_ids[i + 1 :]:
                opportunity = self._compare_markets(
                    market_a_id,
                    markets[market_a_id],
                    market_b_id,
                    markets[market_b_id],
                )
                if opportunity:
                    opportunities.append(opportunity)

        logger.info("Found %d opportunities from %d markets", len(opportunities), len(markets))
        return opportunities

    def _compare_markets(
        self,
        market_a_id: str,
        market_a_data: Dict,
        market_b_id: str,
        market_b_data: Dict,
    ) -> Optional[MarketOpportunity]:
        """Compare two markets and identify arbitrage potential."""
        price_a = market_a_data.get("last_price")
        price_b = market_b_data.get("last_price")

        if price_a is None or price_b is None:
            return None

        spread = abs(price_a - price_b)
        if spread < self.min_spread:
            return None

        # Simple confidence heuristic based on spread size
        confidence = min(spread / 0.1, 1.0)

        if confidence < self.min_confidence:
            return None

        # Estimate profit (simplified)
        estimated_profit = spread * 100  # Assuming $100 notional

        return MarketOpportunity(
            market_a_id=market_a_id,
            market_b_id=market_b_id,
            market_a_price=price_a,
            market_b_price=price_b,
            spread=spread,
            confidence=confidence,
            estimated_profit=estimated_profit,
        )


__all__ = ["MatchingEngine", "MarketOpportunity"]
