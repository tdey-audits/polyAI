"""Main entry point for the trading agent MVP."""

import signal
import sys
import time

from trading_agent.ai_agent import AIAgent
from trading_agent.config import get_logger, load_settings, setup_logging
from trading_agent.polymarket_client import PolymarketClient
from trading_agent.trader import Trader

logger = get_logger(__name__)


class TradingAgentRunner:
    """Main runner for the trading agent."""

    def __init__(self) -> None:
        self.running = False
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)

    def _signal_handler(self, sig, _) -> None:
        logger.info("Received signal %s. Initiating graceful shutdown...", sig)
        self.running = False

    def run(self) -> None:
        """Initialize components and run the main trading loop."""
        settings = load_settings()
        setup_logging(settings)

        logger.info("Starting trading agent with market_id=%s", settings.market_id)
        logger.info("Dry-run mode: %s", settings.dry_run)

        client = PolymarketClient(settings)
        agent = AIAgent(settings)
        trader = Trader(settings=settings, client=client, agent=agent)

        self.running = True
        iteration = 0

        while self.running:
            iteration += 1
            logger.info("=== Trading cycle %s ===", iteration)

            try:
                context = trader.run_cycle()

                if context.execution_result:
                    logger.info(
                        "Execution result: status=%s message=%s",
                        context.execution_result.status,
                        context.execution_result.message,
                    )
                else:
                    logger.info("No trade executed this cycle.")

            except KeyboardInterrupt:
                logger.info("Keyboard interrupt detected. Shutting down...")
                self.running = False
                break
            except Exception as exc:
                logger.error("Error in trading cycle: %s", exc, exc_info=True)

            if settings.max_iterations and iteration >= settings.max_iterations:
                logger.info("Max iterations reached (%s). Stopping.", settings.max_iterations)
                self.running = False

            if not self.running:
                break

            logger.info("Sleeping for %s seconds...", settings.loop_interval)
            time.sleep(settings.loop_interval)

        logger.info("Trading agent stopped after %s cycles.", iteration)


def main() -> None:
    """Entry point."""
    try:
        runner = TradingAgentRunner()
        runner.run()
    except Exception as exc:
        logger.error("Fatal error: %s", exc, exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
