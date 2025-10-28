"""Integration tests for the paper trading pipeline."""

from __future__ import annotations

import asyncio

import psycopg
import pytest
from redis.asyncio import Redis

from trading_agent.arbitrage import ArbitrageAnalyzer
from trading_agent.clients import normalize_kalshi, normalize_polymarket
from trading_agent.config import Settings
from trading_agent.execution import ExecutionPlanner
from trading_agent.matching import MatchingEngine
from trading_agent.polymarket_client import PolymarketClient


async def _persist_summary(dsn: str, expected_profit: float) -> int:
    def _write() -> int:
        with psycopg.connect(dsn, autocommit=True) as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "CREATE TABLE IF NOT EXISTS paper_trades (id SERIAL PRIMARY KEY, expected_profit FLOAT)"
                )
                cur.execute("INSERT INTO paper_trades (expected_profit) VALUES (%s)", (expected_profit,))
                cur.execute("SELECT COUNT(*) FROM paper_trades")
                (count,) = cur.fetchone()
                return int(count)

    return await asyncio.to_thread(_write)


@pytest.mark.integration
@pytest.mark.asyncio
async def test_paper_trading_pipeline(
    polymarket_sample_payload,
    kalshi_sample_payload,
    postgres_connection,
    redis_connection,
    mock_settings: Settings,
) -> None:
    polymarket_market = normalize_polymarket(polymarket_sample_payload)
    kalshi_market = normalize_kalshi(kalshi_sample_payload)

    matching_engine = MatchingEngine(min_spread=0.05, min_confidence=0.2)
    markets = {
        polymarket_market.market_id: {"last_price": polymarket_market.yes_price},
        kalshi_market.market_id: {"last_price": kalshi_market.yes_price},
    }

    opportunities = matching_engine.find_opportunities(markets)
    assert opportunities, "Expected at least one matched opportunity"

    analyzer = ArbitrageAnalyzer(min_expected_profit=1.0)
    plans = analyzer.build_plans(opportunities)
    assert plans, "Analyzer should produce execution plans"

    planner = ExecutionPlanner(mock_settings)
    summaries = planner.simulate(plans)
    assert summaries, "Planner should provide execution summaries"

    summary = summaries[0]
    count = await _persist_summary(postgres_connection, summary.expected_profit)
    assert count >= 1

    redis_client = Redis.from_url(redis_connection, decode_responses=True)
    await redis_client.hset(
        "paper_trading:last_summary",
        mapping={
            "expected_profit": f"{summary.expected_profit:.2f}",
            "order_count": str(len(summary.orders)),
        },
    )
    cached = await redis_client.hgetall("paper_trading:last_summary")
    await redis_client.aclose()

    assert cached["order_count"] == "2"
    assert float(cached["expected_profit"]) == pytest.approx(summary.expected_profit, rel=1e-6)

    polymarket_client = PolymarketClient(mock_settings)
    order = summary.orders[0]
    result = polymarket_client.submit_order(
        market_id=order.market_id,
        outcome="YES" if order.side == "buy" else "NO",
        side=order.side,
        size=order.size,
        price=order.price,
    )
    assert result.status == "SIMULATED"
