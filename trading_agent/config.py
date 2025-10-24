"""Centralized configuration and logging for the trading agent."""

import logging
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Optional, Callable

from dotenv import load_dotenv


@dataclass
class Settings:
    """Trading agent configuration settings."""
    
    # LLM Configuration
    llm_provider: str = "openai"
    llm_api_key: str = ""
    openai_api_key: str = ""
    anthropic_api_key: str = ""
    llm_model: Optional[str] = None
    
    # Trading Configuration
    market_id: str = "BTC-USD"
    dry_run: bool = True
    
    # Risk Limits
    max_position: float = 1.0
    max_notional_per_trade: float = 100.0
    max_daily_loss: float = 1000.0
    min_balance: float = 1000.0
    max_trades_per_hour: int = 10
    
    # Loop Configuration
    loop_interval: int = 60
    max_iterations: Optional[int] = None
    
    # Polymarket Configuration
    polymarket_host: str = "https://clob.polymarket.com"
    polymarket_chain_id: int = 137
    polymarket_private_key: str = ""
    polymarket_api_key: str = ""
    polymarket_api_secret: str = ""
    polymarket_api_passphrase: str = ""
    
    # Kill Switch Configuration
    kill_switch_file: Optional[str] = None
    trading_kill_switch: bool = False
    
    # Logging Configuration
    log_level: str = "INFO"
    log_file: str = "trading_agent.log"


def load_settings() -> Settings:
    """Load settings from environment variables."""
    load_dotenv()
    
    provider_env = (os.getenv("LLM_PROVIDER") or "").strip().lower()
    generic_key = os.getenv("LLM_API_KEY", "")
    openai_key = os.getenv("OPENAI_API_KEY", "")
    anthropic_key = os.getenv("ANTHROPIC_API_KEY", "")

    if provider_env == "openai":
        provider = "openai"
        api_key = generic_key or openai_key
    elif provider_env == "anthropic":
        provider = "anthropic"
        api_key = generic_key or anthropic_key
    else:
        if generic_key or openai_key:
            provider = "openai"
            api_key = generic_key or openai_key
        elif anthropic_key:
            provider = "anthropic"
            api_key = anthropic_key
        else:
            provider = "mock"
            api_key = ""
    
    max_iterations_env = os.getenv("MAX_ITERATIONS")
    max_iterations = int(max_iterations_env) if max_iterations_env and max_iterations_env != "0" else None
    
    kill_switch_env = os.getenv("TRADING_KILL_SWITCH", "").strip().lower()
    kill_switch = kill_switch_env in {"1", "true", "on"}

    dry_run_env = os.getenv("DRY_RUN", "true").strip().lower()
    dry_run = dry_run_env in {"true", "1", "yes", "on"}
    
    return Settings(
        llm_provider=provider,
        llm_api_key=api_key,
        openai_api_key=openai_key,
        anthropic_api_key=anthropic_key,
        llm_model=os.getenv("LLM_MODEL"),
        market_id=os.getenv("MARKET_ID", "BTC-USD"),
        dry_run=dry_run,
        max_position=float(os.getenv("MAX_POSITION", "1.0")),
        max_notional_per_trade=float(os.getenv("MAX_NOTIONAL_PER_TRADE", "100.0")),
        max_daily_loss=float(os.getenv("MAX_DAILY_LOSS", "1000.0")),
        min_balance=float(os.getenv("MIN_BALANCE", "1000.0")),
        max_trades_per_hour=int(os.getenv("MAX_TRADES_PER_HOUR", "10")),
        loop_interval=int(os.getenv("LOOP_INTERVAL", "60")),
        max_iterations=max_iterations,
        polymarket_host=os.getenv("POLYMARKET_HOST", "https://clob.polymarket.com"),
        polymarket_chain_id=int(os.getenv("POLYMARKET_CHAIN_ID", "137")),
        polymarket_private_key=os.getenv("POLYMARKET_PRIVATE_KEY", ""),
        polymarket_api_key=os.getenv("POLYMARKET_API_KEY", ""),
        polymarket_api_secret=os.getenv("POLYMARKET_API_SECRET", ""),
        polymarket_api_passphrase=os.getenv("POLYMARKET_API_PASSPHRASE", ""),
        kill_switch_file=os.getenv("KILL_SWITCH_FILE"),
        trading_kill_switch=kill_switch,
        log_level=os.getenv("LOG_LEVEL", "INFO"),
        log_file=os.getenv("LOG_FILE", "trading_agent.log"),
    )


def setup_logging(settings: Settings) -> None:
    """Configure centralized logging."""
    log_level = getattr(logging, settings.log_level.upper(), logging.INFO)
    
    logging.basicConfig(
        level=log_level,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        handlers=[
            logging.FileHandler(settings.log_file),
            logging.StreamHandler(),
        ],
        force=True,
    )


def get_logger(name: str) -> logging.Logger:
    """Get a logger instance."""
    return logging.getLogger(name)


def create_kill_switch(settings: Settings) -> Callable[[], bool]:
    """Create a kill switch function based on settings."""
    def kill_switch_check() -> bool:
        if settings.trading_kill_switch:
            return True
        
        if settings.kill_switch_file:
            path = Path(settings.kill_switch_file)
            try:
                if path.exists():
                    content = path.read_text(encoding="utf-8").strip().lower()
                    if content in {"1", "true", "on", "halt", "stop"}:
                        return True
            except OSError as exc:
                logger = get_logger(__name__)
                logger.error("Failed to read kill switch file %s: %s", settings.kill_switch_file, exc)
                return True
        
        return False
    
    return kill_switch_check
