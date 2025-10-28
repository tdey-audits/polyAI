"""Shared pytest fixtures for the test suite."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, Generator

import pytest
from testcontainers.postgres import PostgresContainer
from testcontainers.redis import RedisContainer


@pytest.fixture(scope="session")
def postgres_container() -> Generator[PostgresContainer, None, None]:
    """Provide a temporary Postgres instance using testcontainers."""
    container = PostgresContainer("postgres:15-alpine")
    try:
        container.start()
        yield container
    finally:
        container.stop()


@pytest.fixture(scope="session")
def redis_container() -> Generator[RedisContainer, None, None]:
    """Provide a temporary Redis instance using testcontainers."""
    container = RedisContainer("redis:7-alpine")
    try:
        container.start()
        yield container
    finally:
        container.stop()


@pytest.fixture
def postgres_connection(postgres_container: PostgresContainer) -> str:
    """Get the Postgres connection string."""
    # testcontainers returns psycopg2-style url, convert to psycopg3 format
    url = postgres_container.get_connection_url()
    # Replace 'postgresql+psycopg2://' with 'postgresql://'
    return url.replace("postgresql+psycopg2://", "postgresql://")


@pytest.fixture
def redis_connection(redis_container: RedisContainer) -> str:
    """Get the Redis connection string."""
    host = redis_container.get_container_host_ip()
    port = redis_container.get_exposed_port(6379)
    return f"redis://{host}:{port}/0"


@pytest.fixture
def fixture_dir() -> Path:
    """Path to the fixtures directory."""
    return Path(__file__).parent / "fixtures"


@pytest.fixture
def polymarket_sample_payload(fixture_dir: Path) -> Dict[str, Any]:
    """Load the Polymarket sample payload fixture."""
    payload_path = fixture_dir / "polymarket_sample.json"
    with open(payload_path, "r", encoding="utf-8") as f:
        return json.load(f)


@pytest.fixture
def kalshi_sample_payload(fixture_dir: Path) -> Dict[str, Any]:
    """Load the Kalshi sample payload fixture."""
    payload_path = fixture_dir / "kalshi_sample.json"
    with open(payload_path, "r", encoding="utf-8") as f:
        return json.load(f)


@pytest.fixture
def mock_settings():
    """Return a Settings object with test-safe defaults."""
    from trading_agent.config import Settings

    return Settings(
        llm_provider="mock",
        llm_api_key="",
        market_id="test-market",
        dry_run=True,
        max_position=1.0,
        max_notional_per_trade=100.0,
        max_daily_loss=1000.0,
        min_balance=1000.0,
        max_trades_per_hour=10,
        loop_interval=1,
        max_iterations=1,
        polymarket_host="https://test.polymarket.com",
        polymarket_chain_id=137,
        polymarket_private_key="",
        polymarket_api_key="",
        polymarket_api_secret="",
        polymarket_api_passphrase="",
        kill_switch_file=None,
        trading_kill_switch=False,
        log_level="WARNING",
        log_file="test.log",
    )
