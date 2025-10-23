"""Trader module to enforce risk limits and execute trades."""

import logging
import time
from collections import deque
from dataclasses import dataclass
from typing import Callable, Deque, Dict, Optional

from trading_bot.ai_agent import Action, TradingDecision

logger = logging.getLogger(__name__)


@dataclass
class RiskLimits:
    """Risk limits for trading."""
    max_position: float
    max_daily_loss: float
    min_balance: float
    max_trades_per_hour: int
    kill_switch: Optional[Callable[[], bool]] = None


class TradingClient:
    """Abstract trading client interface."""

    def get_position(self, symbol: str) -> float:
        raise NotImplementedError

    def get_average_price(self, symbol: str) -> Optional[float]:
        raise NotImplementedError

    def get_daily_pnl(self) -> float:
        raise NotImplementedError

    def get_balance(self) -> float:
        raise NotImplementedError

    def execute_trade(self, symbol: str, action: Action, size: float, price: Optional[float]) -> Dict:
        raise NotImplementedError


class Trader:
    """Trader class that enforces risk limits and executes trades."""

    def __init__(self, client: TradingClient, risk_limits: RiskLimits, symbol: str):
        self.client = client
        self.risk_limits = risk_limits
        self.symbol = symbol
        self.trade_history: Deque[float] = deque()

    def _within_trade_limit(self) -> bool:
        now = time.time()
        window = 3600  # 1 hour

        while self.trade_history and now - self.trade_history[0] > window:
            self.trade_history.popleft()

        return len(self.trade_history) < self.risk_limits.max_trades_per_hour

    def _check_kill_switch(self) -> bool:
        if self.risk_limits.kill_switch is None:
            return True
        
        try:
            if self.risk_limits.kill_switch():
                logger.warning("Kill switch activated. Halting trading operations.")
                return False
        except Exception as exc:
            logger.error(f"Kill switch check failed: {exc}")
            return False

        return True

    def _can_trade(self, decision: TradingDecision) -> bool:
        if decision.action == Action.HOLD or decision.size == 0:
            logger.info("Decision is HOLD or size 0. No trade execution required.")
            return False

        if not self._check_kill_switch():
            return False

        if not self._within_trade_limit():
            logger.warning("Trade frequency limit reached. Skipping trade.")
            return False

        current_position = self.client.get_position(self.symbol)
        position_after_trade = current_position

        if decision.action == Action.BUY:
            position_after_trade += decision.size
        elif decision.action == Action.SELL:
            position_after_trade -= decision.size

        if abs(position_after_trade) > self.risk_limits.max_position:
            logger.warning(
                "Position limit exceeded. Current: %s, After: %s, Max: %s",
                current_position,
                position_after_trade,
                self.risk_limits.max_position,
            )
            return False

        daily_pnl = self.client.get_daily_pnl()
        if daily_pnl <= -abs(self.risk_limits.max_daily_loss):
            logger.warning(
                "Daily loss limit breached. Current PnL: %s, Limit: %s",
                daily_pnl,
                -abs(self.risk_limits.max_daily_loss),
            )
            return False

        balance = self.client.get_balance()
        if balance < self.risk_limits.min_balance:
            logger.warning(
                "Insufficient balance. Current: %s, Required minimum: %s",
                balance,
                self.risk_limits.min_balance,
            )
            return False

        return True

    def execute(self, decision: TradingDecision) -> Optional[Dict]:
        """Execute a trading decision if risk limits allow."""
        if not self._can_trade(decision):
            return None

        execution_report = self.client.execute_trade(
            symbol=self.symbol,
            action=decision.action,
            size=decision.size,
            price=decision.price,
        )

        self.trade_history.append(time.time())

        logger.info(
            "Trade executed: %s %s @ %s | confidence=%.2f",
            decision.action.value,
            decision.size,
            decision.price if decision.price is not None else "market",
            decision.confidence,
        )

        logger.debug(f"Execution report: {execution_report}")

        return execution_report
