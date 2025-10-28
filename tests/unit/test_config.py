"""Unit tests for trading_agent.config."""

from __future__ import annotations

import os
from pathlib import Path

import pytest

from trading_agent.config import Settings, create_kill_switch, load_settings


@pytest.mark.unit
def test_load_settings_defaults(monkeypatch: pytest.MonkeyPatch) -> None:
    """Ensure load_settings returns sensible defaults when environment is empty."""
    for key in list(os.environ.keys()):
        if key.startswith("POLYMARKET") or key in {
            "LLM_PROVIDER",
            "LLM_API_KEY",
            "OPENAI_API_KEY",
            "ANTHROPIC_API_KEY",
            "MARKET_ID",
            "DRY_RUN",
            "MAX_POSITION",
            "MAX_NOTIONAL_PER_TRADE",
            "MAX_DAILY_LOSS",
            "MIN_BALANCE",
            "MAX_TRADES_PER_HOUR",
            "LOOP_INTERVAL",
            "MAX_ITERATIONS",
            "LOG_LEVEL",
            "LOG_FILE",
            "TRADING_KILL_SWITCH",
            "KILL_SWITCH_FILE",
        }:
            monkeypatch.delenv(key, raising=False)

    settings = load_settings()

    assert isinstance(settings, Settings)
    assert settings.llm_provider == "mock"
    assert settings.dry_run is True
    assert settings.market_id == "BTC-USD"
    assert settings.max_position == pytest.approx(1.0)


@pytest.mark.unit
def test_load_settings_derived_provider(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("OPENAI_API_KEY", "test-openai")
    monkeypatch.delenv("LLM_PROVIDER", raising=False)

    settings = load_settings()

    assert settings.llm_provider == "openai"
    assert settings.llm_api_key == "test-openai"


@pytest.mark.unit
def test_create_kill_switch_file(tmp_path: Path, mock_settings: Settings) -> None:
    kill_file = tmp_path / "kill.txt"
    kill_file.write_text("TRUE", encoding="utf-8")

    mock_settings.kill_switch_file = str(kill_file)
    check = create_kill_switch(mock_settings)

    assert check() is True


@pytest.mark.unit
def test_create_kill_switch_env(mock_settings: Settings) -> None:
    mock_settings.trading_kill_switch = True
    check = create_kill_switch(mock_settings)
    assert check() is True


@pytest.mark.unit
def test_create_kill_switch_safe_on_error(tmp_path: Path, mock_settings: Settings) -> None:
    kill_file = tmp_path / "missing.txt"
    mock_settings.kill_switch_file = str(kill_file / "nested")
    check = create_kill_switch(mock_settings)
    # missing file should return False (safe default)
    assert check() is False
