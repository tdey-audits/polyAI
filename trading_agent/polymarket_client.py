"""Simple Polymarket client wrapper for the MVP trading agent."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, Optional

from .config import Settings, get_logger

try:  # pragma: no cover - optional dependency at scaffold time
    from py_clob_client.client import ClobClient  # type: ignore
except Exception:  # pragma: no cover - fall back to stub when dependency missing
    ClobClient = None  # type: ignore


logger = get_logger(__name__)


@dataclass
class OrderResult:
    """Minimal representation of a submitted order."""

    market_id: str
    outcome: str
    side: str
    size: float
    price: Optional[float]
    status: str
    message: Optional[str] = None


class PolymarketClient:
    """Thin wrapper around ``py-clob-client`` suitable for scaffolding."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._client = self._build_client(settings)

    def _build_client(self, settings: Settings) -> Optional[ClobClient]:  # type: ignore[valid-type]
        if not settings.polymarket_private_key:
            logger.warning(
                "POLYMARKET_PRIVATE_KEY not provided. Polymarket client will operate in read-only mode.",
            )
            return None

        if ClobClient is None:
            logger.warning(
                "py-clob-client is not installed. Install project dependencies to enable trading capabilities.",
            )
            return None

        try:
            return ClobClient(
                host=settings.polymarket_host,
                key=settings.polymarket_private_key,
                api_key=settings.polymarket_api_key or None,
                api_secret=settings.polymarket_api_secret or None,
                api_passphrase=settings.polymarket_api_passphrase or None,
                chain_id=settings.polymarket_chain_id,
            )
        except Exception as exc:  # pragma: no cover - depends on external library
            logger.error("Failed to initialize Polymarket client: %s", exc)
            return None

    def fetch_market_snapshot(self, market_id: str) -> Dict[str, Any]:
        """Return basic market data required by the agent."""
        logger.debug("Fetching market snapshot for market_id=%s", market_id)

        if self._client:
            try:  # pragma: no cover - depends on third-party client implementation
                response = self._client.get_market(market_id)  # type: ignore[attr-defined]
                if isinstance(response, dict):
                    return response
            except AttributeError:
                logger.debug("Underlying CLOB client does not expose get_market; returning stub data.")
            except Exception as exc:  # pragma: no cover - external dependency may raise
                logger.error("Error fetching market data via Polymarket client: %s", exc)

        # Provide scaffold data so that the rest of the pipeline can run in dry-run mode.
        return {
            "market_id": market_id,
            "last_price": 0.5,
            "bid": 0.49,
            "ask": 0.51,
            "volume_24h": 0.0,
        }

    def submit_order(
        self,
        *,
        market_id: str,
        outcome: str,
        side: str,
        size: float,
        price: Optional[float] = None,
    ) -> OrderResult:
        """Submit an order or simulate one in dry-run mode."""
        logger.info(
            "Submitting order: market_id=%s outcome=%s side=%s size=%s price=%s",
            market_id,
            outcome,
            side,
            size,
            price if price is not None else "market",
        )

        if not self._client:
            logger.info("No Polymarket client available; returning simulated order result.")
            return OrderResult(
                market_id=market_id,
                outcome=outcome,
                side=side,
                size=size,
                price=price,
                status="SIMULATED",
                message="py-clob-client not configured",
            )

        try:  # pragma: no cover - real submission depends on external service
            result = self._client.post_order(
                market=market_id,
                outcome=outcome,
                side=side,
                size=size,
                price=price,
            )
            return OrderResult(
                market_id=market_id,
                outcome=outcome,
                side=side,
                size=size,
                price=price,
                status="FILLED",
                message=str(result),
            )
        except Exception as exc:
            logger.error("Failed to submit order: %s", exc)
            return OrderResult(
                market_id=market_id,
                outcome=outcome,
                side=side,
                size=size,
                price=price,
                status="ERROR",
                message=str(exc),
            )
