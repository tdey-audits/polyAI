"""Client utilities for normalizing exchange payloads."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict

from .config import get_logger

logger = get_logger(__name__)


@dataclass
class NormalizedMarket:
    """Exchange-agnostic market representation."""

    exchange: str
    market_id: str
    event: str
    yes_price: float
    no_price: float
    volume: float

    @property
    def midpoint(self) -> float:
        return (self.yes_price + (1.0 - self.no_price)) / 2


def normalize_polymarket(payload: Dict[str, Any]) -> NormalizedMarket:
    """Normalize a Polymarket payload into a generic structure."""
    market_id = payload.get("id") or payload.get("market_id", "unknown")
    event = payload.get("question", "unknown-event")
    last_price = float(payload.get("lastPrice", payload.get("last_price", 0.5)))

    yes_price = float(payload.get("bestAsk", payload.get("yes_price", last_price)))
    no_price = 1.0 - yes_price
    volume = float(payload.get("volume24h", payload.get("volume", 0.0)))

    logger.debug("Normalized Polymarket payload id=%s", market_id)
    return NormalizedMarket(
        exchange="Polymarket",
        market_id=str(market_id),
        event=str(event),
        yes_price=yes_price,
        no_price=no_price,
        volume=volume,
    )


def normalize_kalshi(payload: Dict[str, Any]) -> NormalizedMarket:
    """Normalize a Kalshi payload."""
    market_id = payload.get("id") or payload.get("ticker", "unknown")
    event = payload.get("title", "unknown-event")
    yes_price_raw = float(payload.get("yes_price", 0.5))
    no_price_raw = float(payload.get("no_price", 0.5))

    # Kalshi prices expressed in cents
    yes_price = yes_price_raw / 100.0
    no_price = no_price_raw / 100.0

    volume = float(payload.get("volume", 0))

    logger.debug("Normalized Kalshi payload id=%s", market_id)
    return NormalizedMarket(
        exchange="Kalshi",
        market_id=str(market_id),
        event=str(event),
        yes_price=yes_price,
        no_price=no_price,
        volume=volume,
    )


__all__ = ["NormalizedMarket", "normalize_polymarket", "normalize_kalshi"]
