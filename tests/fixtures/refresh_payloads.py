"""Utility script to refresh stored exchange payload fixtures."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
from typing import Any, Dict

import requests

POLYMARKET_URL_TEMPLATE = "https://clob.polymarket.com/markets/{market_id}"
KALSHI_URL_TEMPLATE = "https://api.kalshi.com/v1/markets/{market_id}"

FIXTURE_DIR = Path(__file__).resolve().parent
POLYMARKET_FIXTURE = FIXTURE_DIR / "polymarket_sample.json"
KALSHI_FIXTURE = FIXTURE_DIR / "kalshi_sample.json"


def _fetch(url: str, headers: Dict[str, str]) -> Dict[str, Any]:
    response = requests.get(url, headers=headers, timeout=15)
    response.raise_for_status()
    return response.json()


def refresh_polymarket(market_id: str, api_key: str | None = None) -> None:
    headers = {"User-Agent": "trading-agent-test-harness"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"

    payload = _fetch(POLYMARKET_URL_TEMPLATE.format(market_id=market_id), headers)
    POLYMARKET_FIXTURE.write_text(json.dumps(payload, indent=4, sort_keys=True), encoding="utf-8")


def refresh_kalshi(market_id: str, api_key: str | None = None) -> None:
    headers = {"User-Agent": "trading-agent-test-harness"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"

    payload = _fetch(KALSHI_URL_TEMPLATE.format(market_id=market_id), headers)
    KALSHI_FIXTURE.write_text(json.dumps(payload, indent=4, sort_keys=True), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Refresh exchange payload fixtures.")
    parser.add_argument("exchange", choices=["polymarket", "kalshi", "both"], help="Exchange to refresh")
    parser.add_argument("market_id", help="Market identifier to fetch")

    args = parser.parse_args()

    polymarket_key = os.getenv("POLYMARKET_API_KEY") or os.getenv("POLYMARKET_BEARER_TOKEN")
    kalshi_key = os.getenv("KALSHI_API_KEY")

    if args.exchange in {"polymarket", "both"}:
        refresh_polymarket(args.market_id, polymarket_key)
        print(f"Updated {POLYMARKET_FIXTURE}")

    if args.exchange in {"kalshi", "both"}:
        refresh_kalshi(args.market_id, kalshi_key)
        print(f"Updated {KALSHI_FIXTURE}")


if __name__ == "__main__":
    main()
