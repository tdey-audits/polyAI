"""Main trading loop orchestrating AI decisions and trade execution."""

import logging
import os
import signal
import sys
import time
from pathlib import Path
from typing import Any, Dict, Optional

from trading_bot.ai_agent import AIAgent
from trading_bot.trader import RiskLimits, Trader, TradingClient

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("trading_bot.log"),
        logging.StreamHandler(),
    ],
)

logger = logging.getLogger(__name__)


class MockTradingClient(TradingClient):
    """Mock trading client for development and testing."""

    def __init__(self) -> None:
        self.position = 0.0
        self.avg_price = 0.0
        self.balance = 10_000.0
        self.daily_pnl = 0.0
        self.trades: list[Dict[str, Any]] = []

    def get_position(self, symbol: str) -> float:
        return self.position

    def get_average_price(self, symbol: str) -> Optional[float]:
        return self.avg_price if self.position else None

    def get_daily_pnl(self) -> float:
        return self.daily_pnl

    def get_balance(self) -> float:
        return self.balance

    def execute_trade(self, symbol: str, action, size: float, price: Optional[float]) -> Dict[str, Any]:
        from trading_bot.ai_agent import Action  # Local import to avoid circular dependency

        exec_price = price if price is not None else 50_000.0

        if action == Action.BUY:
            total_cost = self.position * self.avg_price + size * exec_price
            new_position = self.position + size
            self.balance -= size * exec_price
            self.position = new_position
            if new_position > 0:
                self.avg_price = total_cost / new_position
        elif action == Action.SELL:
            cost_basis = self.avg_price if self.avg_price else exec_price
            self.position -= size
            self.balance += size * exec_price
            realised = (exec_price - cost_basis) * size
            self.daily_pnl += realised
            if self.position <= 0:
                self.avg_price = 0.0
        else:
            raise ValueError(f"Unsupported action: {action}")

        trade_record = {
            "symbol": symbol,
            "action": action.value,
            "size": size,
            "price": exec_price,
            "timestamp": time.time(),
            "balance": self.balance,
            "position": self.position,
            "daily_pnl": self.daily_pnl,
        }
        self.trades.append(trade_record)

        return trade_record


class TradingBot:
    """Orchestrates the trading workflow."""

    def __init__(
        self,
        ai_agent: AIAgent,
        trader: Trader,
        client: TradingClient,
        symbol: str,
        loop_interval: int = 60,
        max_iterations: Optional[int] = None,
    ) -> None:
        self.ai_agent = ai_agent
        self.trader = trader
        self.client = client
        self.symbol = symbol
        self.loop_interval = loop_interval
        self.max_iterations = max_iterations
        self.running = False

        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)

    def _signal_handler(self, sig, _) -> None:
        logger.info("Received signal %s. Initiating graceful shutdown...", sig)
        self.running = False

    def _fetch_market_data(self) -> Dict[str, Any]:
        try:
            market_data = {
                "symbol": self.symbol,
                "timestamp": time.time(),
                "current_price": 50_000.0,
                "price_change_24h": 2.5,
                "volume": 1_000_000,
                "bid": 49_995.0,
                "ask": 50_005.0,
                "balance": self.client.get_balance(),
                "position": {
                    "quantity": self.client.get_position(self.symbol),
                    "avg_price": self.client.get_average_price(self.symbol) or 0.0,
                },
                "indicators": {
                    "rsi": 48.2,
                    "sma_50": 49_800.0,
                    "sma_200": 47_000.0,
                    "volatility": 1.8,
                },
                "recent_trades": self.client.trades[-5:] if hasattr(self.client, "trades") else [],
            }

            logger.info("Fetched market data for %s", self.symbol)
            return market_data

        except Exception as exc:
            logger.error("Error fetching market data: %s", exc, exc_info=True)
            raise

    def _should_continue(self) -> bool:
        if not self.running:
            logger.info("Running flag cleared. Stopping trading loop.")
            return False

        kill_switch = self.trader.risk_limits.kill_switch
        if kill_switch is not None:
            try:
                if kill_switch():
                    logger.warning("Kill switch activated. Stopping trading loop.")
                    return False
            except Exception as exc:
                logger.error("Kill switch check failed: %s", exc)
                return False

        return True

    def run(self) -> None:
        logger.info(
            "Starting trading bot for %s (interval=%ss, max_iterations=%s)",
            self.symbol,
            self.loop_interval,
            self.max_iterations or "∞",
        )

        self.running = True
        iteration = 0

        while self._should_continue():
            iteration += 1
            logger.info("=== Trading loop iteration %s ===", iteration)

            try:
                market_data = self._fetch_market_data()
                decision = self.ai_agent.get_decision(market_data)

                logger.info(
                    "AI Decision: %s size=%.4f price=%s confidence=%.2f",
                    decision.action.value,
                    decision.size,
                    decision.price if decision.price is not None else "market",
                    decision.confidence,
                )
                if decision.reasoning:
                    logger.info("Reasoning: %s", decision.reasoning)

                execution_result = self.trader.execute(decision)

                if execution_result:
                    logger.info("Trade executed successfully.")
                else:
                    logger.info("Trade skipped (risk limits failed or hold decision).")

            except KeyboardInterrupt:  # pragma: no cover - interactive handling
                logger.info("Keyboard interrupt detected. Shutting down...")
                self.running = False
                break
            except Exception as exc:
                logger.error("Error in trading loop: %s", exc, exc_info=True)

            if self.max_iterations and iteration >= self.max_iterations:
                logger.info("Max iterations reached (%s). Stopping loop.", self.max_iterations)
                self.running = False

            if not self.running:
                break

            logger.info("Sleeping for %s seconds...", self.loop_interval)
            time.sleep(self.loop_interval)

        logger.info("Trading bot stopped after %s iterations.", iteration)


def _kill_switch_from_config(kill_switch_file: Optional[str]) -> bool:
    """Return True if kill switch conditions are met."""

    env_flag = os.getenv("TRADING_KILL_SWITCH", "").strip().lower()
    if env_flag in {"1", "true", "on", "halt", "stop"}:
        return True

    if kill_switch_file:
        path = Path(kill_switch_file)
        try:
            if path.exists():
                content = path.read_text(encoding="utf-8").strip().lower()
                if content in {"1", "true", "on", "halt", "stop"}:
                    return True
        except OSError as exc:
            logger.error("Failed to read kill switch file %s: %s", kill_switch_file, exc)
            return True

    return False


def load_config() -> Dict[str, Any]:
    """Load configuration from environment variables."""

    api_key = os.getenv("LLM_API_KEY", "")
    provider_env = os.getenv("LLM_PROVIDER")
    provider = provider_env or ("openai" if api_key else "mock")

    max_iterations_env = os.getenv("MAX_ITERATIONS")
    max_iterations = int(max_iterations_env) if max_iterations_env else None

    config = {
        "provider": provider,
        "api_key": api_key,
        "model": os.getenv("LLM_MODEL"),
        "symbol": os.getenv("TRADING_SYMBOL", "BTC/USD"),
        "max_position": float(os.getenv("MAX_POSITION", "1.0")),
        "max_daily_loss": float(os.getenv("MAX_DAILY_LOSS", "1000.0")),
        "min_balance": float(os.getenv("MIN_BALANCE", "1000.0")),
        "max_trades_per_hour": int(os.getenv("MAX_TRADES_PER_HOUR", "10")),
        "loop_interval": int(os.getenv("LOOP_INTERVAL", "60")),
        "kill_switch_file": os.getenv("KILL_SWITCH_FILE"),
        "max_iterations": max_iterations,
    }

    if provider == "mock":
        logger.info("LLM provider in mock mode (no external API calls).")
    elif not api_key:
        logger.warning("No API key provided; mock mode will be used.")

    return config


def main() -> None:
    """Main entry point for the trading bot."""

    logger.info("Initializing trading bot...")

    config = load_config()

    def kill_switch_check() -> bool:
        return _kill_switch_from_config(config["kill_switch_file"])

    try:
        ai_agent = AIAgent(
            provider=config["provider"],
            api_key=config["api_key"],
            model=config["model"],
        )

        client = MockTradingClient()

        risk_limits = RiskLimits(
            max_position=config["max_position"],
            max_daily_loss=config["max_daily_loss"],
            min_balance=config["min_balance"],
            max_trades_per_hour=config["max_trades_per_hour"],
            kill_switch=kill_switch_check,
        )

        trader = Trader(
            client=client,
            risk_limits=risk_limits,
            symbol=config["symbol"],
        )

        bot = TradingBot(
            ai_agent=ai_agent,
            trader=trader,
            client=client,
            symbol=config["symbol"],
            loop_interval=config["loop_interval"],
            max_iterations=config["max_iterations"],
        )

        bot.run()

    except Exception as exc:
        logger.error("Fatal error: %s", exc, exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
