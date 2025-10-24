"""Risk management and execution logic for the MVP trading agent."""

from __future__ import annotations

import time
from collections import deque
from dataclasses import dataclass
from typing import Deque, Optional

from .ai_agent import Action, AIAgent, TradingDecision
from .config import Settings, create_kill_switch, get_logger
from .polymarket_client import OrderResult, PolymarketClient


@dataclass
class TradeContext:
    """Contextual information returned after executing a trading cycle."""

    market_snapshot: dict
    decision: TradingDecision
    execution_result: Optional[OrderResult]


class Trader:
    """Coordinates the AI agent, risk checks, and order execution."""

    def __init__(self, *, settings: Settings, client: PolymarketClient, agent: AIAgent) -> None:
        self._settings = settings
        self._client = client
        self._agent = agent
        self._logger = get_logger(__name__)
        self._kill_switch = create_kill_switch(settings)
        self._trade_timestamps: Deque[float] = deque()
        self._loss_accumulator: float = 0.0

    def run_cycle(self) -> TradeContext:
        """Fetch market data, request a decision, and (optionally) execute a trade."""
        if self._kill_switch():
            self._logger.warning("Kill switch activated. Skipping trading cycle.")
            return TradeContext(
                market_snapshot={},
                decision=TradingDecision(Action.HOLD, 0.0, None, 0.0, "Kill switch active"),
                execution_result=None,
            )

        market_snapshot = self._client.fetch_market_snapshot(self._settings.market_id)
        decision = self._agent.get_decision(market_snapshot)

        self._logger.info(
            "Decision for market %s: action=%s size=%s price=%s confidence=%.2f",
            self._settings.market_id,
            decision.action,
            decision.size,
            decision.price if decision.price is not None else "market",
            decision.confidence,
        )
        if decision.reasoning:
            self._logger.debug("Reasoning: %s", decision.reasoning)

        execution_result = None
        if self._should_execute(decision, market_snapshot):
            execution_result = self._execute(decision)

        return TradeContext(
            market_snapshot=market_snapshot,
            decision=decision,
            execution_result=execution_result,
        )

    def _should_execute(self, decision: TradingDecision, market_snapshot: dict) -> bool:
        if decision.action is Action.HOLD or decision.size <= 0:
            self._logger.info("Hold decision received; no trade executed.")
            return False

        if not self._within_rate_limit():
            self._logger.warning("Rate limit exceeded; skipping execution.")
            return False

        if not self._within_size_limit(decision):
            self._logger.warning("Decision exceeds max position size; skipping execution.")
            return False

        if not self._within_notional_limit(decision, market_snapshot):
            self._logger.warning("Decision exceeds max notional per trade; skipping execution.")
            return False

        if not self._within_loss_limit():
            self._logger.error("Daily loss threshold reached; refusing to trade.")
            return False

        return True

    def _within_rate_limit(self) -> bool:
        now = time.time()
        window = 3600  # one hour

        while self._trade_timestamps and now - self._trade_timestamps[0] > window:
            self._trade_timestamps.popleft()

        return len(self._trade_timestamps) < self._settings.max_trades_per_hour

    def _within_size_limit(self, decision: TradingDecision) -> bool:
        return decision.size <= self._settings.max_position

    def _within_notional_limit(self, decision: TradingDecision, market_snapshot: dict) -> bool:
        reference_price = decision.price or market_snapshot.get("last_price")
        if reference_price is None:
            self._logger.warning("No price information available; rejecting trade for safety.")
            return False

        notional = abs(decision.size * reference_price)
        return notional <= self._settings.max_notional_per_trade

    def _within_loss_limit(self) -> bool:
        return abs(self._loss_accumulator) < self._settings.max_daily_loss

    def _execute(self, decision: TradingDecision) -> OrderResult:
        market_id = self._settings.market_id
        price = decision.price
        size = decision.size

        if self._settings.dry_run:
            self._logger.info(
                "Dry-run mode enabled. Simulating %s order for market %s (size=%s price=%s).",
                decision.action.value,
                market_id,
                size,
                price if price is not None else "market",
            )
            self._trade_timestamps.append(time.time())
            return OrderResult(
                market_id=market_id,
                outcome="",
                side=decision.action.value,
                size=size,
                price=price,
                status="SIMULATED",
                message="dry_run",
            )

        result = self._client.submit_order(
            market_id=market_id,
            outcome="",
            side=decision.action.value,
            size=size,
            price=price,
        )

        self._trade_timestamps.append(time.time())
        self._update_loss_accumulator(result)
        return result

    def _update_loss_accumulator(self, result: OrderResult) -> None:
        if result.status != "FILLED" or result.price is None:
            return

        # This is a placeholder for proper PnL tracking. For scaffolding purposes we use notional.
        trade_loss_proxy = result.size * (result.price - 0.5)
        self._loss_accumulator += trade_loss_proxy


__all__ = ["Trader", "TradeContext"]
