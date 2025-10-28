"""AI agent module for making trading decisions."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any, Dict, Optional

from .config import Settings, get_logger

logger = get_logger(__name__)


class Action(str, Enum):
    """Trading actions."""

    BUY = "buy"
    SELL = "sell"
    HOLD = "hold"


@dataclass
class TradingDecision:
    """Represents a trading decision from the AI agent."""

    action: Action
    size: float
    price: Optional[float]
    confidence: float
    reasoning: Optional[str] = None


class AIAgent:
    """AI agent that provides trading decisions."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._provider = settings.llm_provider.lower()
        self._api_key = settings.llm_api_key
        if not self._api_key:
            if self._provider == "openai":
                self._api_key = settings.openai_api_key
            elif self._provider == "anthropic":
                self._api_key = settings.anthropic_api_key
        self._model = settings.llm_model

        if self._provider in {"openai", "anthropic"} and not self._api_key:
            logger.warning(
                "No API key provided for %s; falling back to mock mode.",
                self._provider,
            )
            self._provider = "mock"

        logger.info("Initialized AI agent with provider: %s", self._provider)

    def get_decision(self, market_data: Dict[str, Any]) -> TradingDecision:
        """Generate a trading decision based on market data."""
        logger.debug("Generating trading decision for market data: %s", market_data)

        if self._provider == "openai":
            return self._get_openai_decision(market_data)
        elif self._provider == "anthropic":
            return self._get_anthropic_decision(market_data)
        else:
            return self._get_mock_decision(market_data)

    def _get_openai_decision(self, market_data: Dict[str, Any]) -> TradingDecision:
        """Get a trading decision using OpenAI API."""
        try:
            import openai

            prompt = self._build_prompt(market_data)
            model = self._model or "gpt-4"

            client = openai.OpenAI(api_key=self._api_key)
            response = client.chat.completions.create(
                model=model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are a trading advisor. Respond with JSON: {action: buy/sell/hold, size: float, price: float or null, confidence: float 0-1, reasoning: string}",
                    },
                    {"role": "user", "content": prompt},
                ],
                temperature=0.7,
            )

            content = response.choices[0].message.content
            if content:
                return self._parse_decision(content)
            else:
                logger.warning("OpenAI returned empty response; falling back to hold.")
                return TradingDecision(
                    action=Action.HOLD,
                    size=0.0,
                    price=None,
                    confidence=0.0,
                    reasoning="No response from OpenAI",
                )

        except Exception as exc:
            logger.error("Error getting OpenAI decision: %s", exc)
            return TradingDecision(
                action=Action.HOLD,
                size=0.0,
                price=None,
                confidence=0.0,
                reasoning=f"Error: {exc}",
            )

    def _get_anthropic_decision(self, market_data: Dict[str, Any]) -> TradingDecision:
        """Get a trading decision using Anthropic API."""
        try:
            import anthropic

            prompt = self._build_prompt(market_data)
            model = self._model or "claude-3-sonnet-20240229"

            client = anthropic.Anthropic(api_key=self._api_key)
            response = client.messages.create(
                model=model,
                max_tokens=1024,
                messages=[
                    {"role": "user", "content": prompt},
                ],
            )

            content_block = response.content[0] if response.content else None
            content = getattr(content_block, "text", None)
            if content:
                return self._parse_decision(str(content))
            else:
                logger.warning("Anthropic returned empty response; falling back to hold.")
                return TradingDecision(
                    action=Action.HOLD,
                    size=0.0,
                    price=None,
                    confidence=0.0,
                    reasoning="No response from Anthropic",
                )

        except Exception as exc:
            logger.error("Error getting Anthropic decision: %s", exc)
            return TradingDecision(
                action=Action.HOLD,
                size=0.0,
                price=None,
                confidence=0.0,
                reasoning=f"Error: {exc}",
            )

    def _get_mock_decision(self, market_data: Dict[str, Any]) -> TradingDecision:
        """Generate a mock trading decision using simple heuristics."""
        current_price = market_data.get("last_price", 0.5)

        if current_price < 0.45:
            return TradingDecision(
                action=Action.BUY,
                size=0.1,
                price=None,
                confidence=0.6,
                reasoning="Mock: Price below 0.45, buying signal",
            )
        elif current_price > 0.55:
            return TradingDecision(
                action=Action.SELL,
                size=0.1,
                price=None,
                confidence=0.6,
                reasoning="Mock: Price above 0.55, selling signal",
            )
        else:
            return TradingDecision(
                action=Action.HOLD,
                size=0.0,
                price=None,
                confidence=0.8,
                reasoning="Mock: Price in neutral range, holding",
            )

    def _build_prompt(self, market_data: Dict[str, Any]) -> str:
        """Build a prompt for the LLM based on market data."""
        return f"""
You are a trading advisor analyzing market data. Based on the following information, provide a trading decision:

Market Data:
{market_data}

Respond with a JSON object containing:
- action: "buy", "sell", or "hold"
- size: the quantity to trade (float, 0 for hold)
- price: target price (float or null for market order)
- confidence: confidence level from 0.0 to 1.0
- reasoning: brief explanation of your decision

Remember to consider risk management and only trade when you have sufficient confidence.
"""

    def _parse_decision(self, content: str) -> TradingDecision:
        """Parse LLM response into a TradingDecision."""
        import json
        import re

        try:
            json_match = re.search(r"\{.*\}", content, re.DOTALL)
            if json_match:
                data = json.loads(json_match.group())
            else:
                data = json.loads(content)

            action_str = data.get("action", "hold").lower()
            action = Action(action_str)

            return TradingDecision(
                action=action,
                size=float(data.get("size", 0.0)),
                price=data.get("price"),
                confidence=float(data.get("confidence", 0.0)),
                reasoning=data.get("reasoning"),
            )

        except Exception as exc:
            logger.error("Failed to parse LLM response: %s", exc)
            return TradingDecision(
                action=Action.HOLD,
                size=0.0,
                price=None,
                confidence=0.0,
                reasoning=f"Parse error: {exc}",
            )
