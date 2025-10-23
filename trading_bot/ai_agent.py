"""AI Agent for trading decisions using LLM providers or heuristic mock mode."""

import json
import logging
from dataclasses import dataclass
from enum import Enum
from typing import Any, Dict, Optional

logger = logging.getLogger(__name__)


class Action(Enum):
    """Trading action types."""

    BUY = "buy"
    SELL = "sell"
    HOLD = "hold"


@dataclass
class TradingDecision:
    """Structured trading decision produced by the AI agent."""

    action: Action
    size: float
    price: Optional[float]
    confidence: float
    reasoning: Optional[str] = None

    def __post_init__(self) -> None:
        if not 0 <= self.confidence <= 1:
            raise ValueError(f"Confidence must be between 0 and 1, got {self.confidence}")
        if self.size < 0:
            raise ValueError(f"Size must be non-negative, got {self.size}")


class AIAgent:
    """AI agent responsible for producing trading decisions via an LLM."""

    def __init__(
        self,
        provider: str,
        api_key: Optional[str],
        model: Optional[str] = None,
        temperature: float = 0.7,
        system_prompt: Optional[str] = None,
    ) -> None:
        """
        Initialize AI agent.

        Args:
            provider: LLM provider identifier ("openai", "anthropic", or "mock").
            api_key: API key for the provider (ignored for mock mode).
            model: Model name (defaults per provider if omitted).
            temperature: Sampling temperature for the LLM (0.0-1.0).
            system_prompt: Optional system prompt to steer LLM behaviour.
        """

        self.provider = (provider or "mock").lower()
        self.api_key = (api_key or "").strip()
        self.temperature = temperature
        self.model = model
        self.system_prompt = (
            system_prompt
            or "You are a professional trading AI that provides concise, factual decisions in structured JSON format."
        )
        self.client: Any = None

        if self.provider not in {"openai", "anthropic"} or not self.api_key:
            if self.provider in {"openai", "anthropic"} and not self.api_key:
                logger.warning(
                    "API key not provided for provider '%s'. Falling back to mock mode.",
                    self.provider,
                )
            self.provider = "mock"
            self.model = "mock"
            logger.info("Initialized AI agent in mock (heuristic) mode.")
            return

        if self.provider == "openai":
            try:
                import openai  # type: ignore
            except ImportError as exc:  # pragma: no cover - import error path
                raise ImportError("openai package not installed. Install with: pip install openai") from exc

            self.client = openai.OpenAI(api_key=self.api_key)
            self.model = self.model or "gpt-4"

        elif self.provider == "anthropic":
            try:
                import anthropic  # type: ignore
            except ImportError as exc:  # pragma: no cover - import error path
                raise ImportError("anthropic package not installed. Install with: pip install anthropic") from exc

            self.client = anthropic.Anthropic(api_key=self.api_key)
            self.model = self.model or "claude-3-5-sonnet-20241022"

        logger.info("Initialized AI agent with provider=%s, model=%s", self.provider, self.model)

    # ------------------------------------------------------------------
    # Market context & prompt construction
    # ------------------------------------------------------------------
    def gather_market_context(self, market_data: Dict[str, Any]) -> str:
        """Format raw market data into a human-readable context block."""

        context_parts = []

        if "symbol" in market_data:
            context_parts.append(f"Symbol: {market_data['symbol']}")

        if "current_price" in market_data and market_data["current_price"] is not None:
            context_parts.append(f"Current Price: ${float(market_data['current_price']):,.2f}")

        if "price_change_24h" in market_data and market_data["price_change_24h"] is not None:
            change = float(market_data["price_change_24h"])
            context_parts.append(f"24h Price Change: {change:+.2f}%")

        if "volume" in market_data and market_data["volume"] is not None:
            context_parts.append(f"Volume: {float(market_data['volume']):,.0f}")

        if "bid" in market_data and "ask" in market_data:
            bid = market_data["bid"]
            ask = market_data["ask"]
            if bid is not None and ask is not None:
                spread = float(ask) - float(bid)
                context_parts.append(
                    f"Bid: ${float(bid):,.2f}, Ask: ${float(ask):,.2f}, Spread: ${spread:,.2f}"
                )

        position = market_data.get("position") or {}
        if isinstance(position, dict) and position:
            qty = float(position.get("quantity", 0.0))
            avg_price = float(position.get("avg_price", 0.0)) if position.get("avg_price") else 0.0
            context_parts.append(f"Current Position: {qty} @ avg ${avg_price:,.2f}")

        if "balance" in market_data and market_data["balance"] is not None:
            context_parts.append(f"Available Balance: ${float(market_data['balance']):,.2f}")

        indicators = market_data.get("indicators")
        if isinstance(indicators, dict) and indicators:
            formatted = []
            for key, value in indicators.items():
                if isinstance(value, (int, float)):
                    formatted.append(f"{key}: {float(value):.2f}")
                else:
                    formatted.append(f"{key}: {value}")
            context_parts.append("Technical Indicators: " + ", ".join(formatted))

        recent_trades = market_data.get("recent_trades")
        if isinstance(recent_trades, list):
            context_parts.append(f"Recent Trades: {len(recent_trades)} trades in last window")

        return "\n".join(context_parts)

    def craft_prompt(self, market_context: str) -> str:
        """Craft the LLM prompt for generating a structured trading decision."""

        prompt = f"""You are an expert trading AI assistant. Analyze the following market data and provide a trading decision.

Market Context:
{market_context}

Based on this information, provide a trading decision in the following JSON format:
{{
    "action": "buy" | "sell" | "hold",
    "size": <numeric value for quantity to trade, 0 if hold>,
    "price": <target price for limit order, or null for market order>,
    "confidence": <confidence level between 0.0 and 1.0>,
    "reasoning": "<brief explanation of your decision>"
}}

Rules:
- action: Must be "buy", "sell", or "hold"
- size: Must be a positive number (or 0 for hold)
- price: Can be null for market orders or a specific price for limit orders
- confidence: Float between 0.0 (no confidence) and 1.0 (very confident)
- reasoning: Brief explanation (1-2 sentences)

Respond ONLY with the JSON object, no additional commentary."""

        return prompt

    # ------------------------------------------------------------------
    # LLM interaction & parsing
    # ------------------------------------------------------------------
    def call_llm(self, prompt: str) -> str:
        """Invoke the configured LLM provider with the supplied prompt."""

        if self.provider == "mock":  # pragma: no cover - guard against misuse
            raise RuntimeError("LLM call requested while in mock mode.")

        try:
            if self.provider == "openai":
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": self.system_prompt},
                        {"role": "user", "content": prompt},
                    ],
                    temperature=self.temperature,
                    max_tokens=500,
                )
                return response.choices[0].message.content.strip()

            if self.provider == "anthropic":
                response = self.client.messages.create(
                    model=self.model,
                    max_tokens=500,
                    temperature=self.temperature,
                    messages=[
                        {"role": "user", "content": prompt},
                    ],
                    system=self.system_prompt,
                )
                return response.content[0].text.strip()

        except Exception as exc:  # pragma: no cover - network/SDK errors
            logger.error("Error calling LLM provider %s: %s", self.provider, exc)
            raise

        raise RuntimeError(f"Unsupported LLM provider: {self.provider}")

    def parse_decision(self, response_text: str) -> TradingDecision:
        """Parse the raw LLM response into a structured :class:`TradingDecision`."""

        try:
            cleaned = response_text.strip()

            if cleaned.startswith("```json"):
                cleaned = cleaned[7:]
            if cleaned.startswith("```"):
                cleaned = cleaned[3:]
            if cleaned.endswith("```"):
                cleaned = cleaned[:-3]

            cleaned = cleaned.strip()
            data = json.loads(cleaned)

            action_str = str(data.get("action", "")).lower()
            try:
                action = Action(action_str)
            except ValueError as exc:
                raise ValueError(f"Invalid action received: {action_str}") from exc

            size = float(data.get("size", 0))
            raw_price = data.get("price")
            price = float(raw_price) if raw_price is not None else None
            confidence = float(data.get("confidence", 0.5))
            reasoning = data.get("reasoning")

            decision = TradingDecision(
                action=action,
                size=size,
                price=price,
                confidence=confidence,
                reasoning=reasoning,
            )

            logger.info(
                "Parsed decision: action=%s size=%s price=%s confidence=%.2f",
                decision.action.value,
                decision.size,
                decision.price,
                decision.confidence,
            )
            return decision

        except json.JSONDecodeError as exc:
            logger.error("Failed to parse JSON response: %s\nResponse: %s", exc, response_text)
            raise ValueError("Invalid JSON response from LLM") from exc
        except (KeyError, TypeError, ValueError) as exc:
            logger.error("Invalid decision structure: %s\nResponse: %s", exc, response_text)
            raise ValueError("Invalid decision structure from LLM") from exc

    # ------------------------------------------------------------------
    # Mock / heuristic mode
    # ------------------------------------------------------------------
    def _mock_decision(self, market_data: Dict[str, Any]) -> TradingDecision:
        """Produce a heuristic decision when operating without an LLM."""

        price = float(market_data.get("current_price") or 0.0)
        change = float(market_data.get("price_change_24h") or 0.0)
        balance = float(market_data.get("balance") or 0.0)
        position = market_data.get("position") or {}
        current_qty = float(position.get("quantity", 0.0)) if isinstance(position, dict) else 0.0

        buy_threshold = 0.75
        sell_threshold = -0.75

        if change >= buy_threshold:
            action = Action.BUY
        elif change <= sell_threshold:
            action = Action.SELL
        else:
            action = Action.HOLD

        confidence = max(0.0, min(abs(change) / 10, 0.9))

        if action == Action.BUY and price > 0 and balance > 0:
            spend_fraction = min(max(change / 10, 0.05), 0.2)  # deploy 5-20% of balance
            notional = balance * spend_fraction
            size = round(notional / price, 6)
            price_target = round(price * 0.999, 2)
            reasoning = f"Positive momentum (+{change:.2f}%) suggests accumulating the asset."
        elif action == Action.SELL and price > 0 and current_qty > 0:
            sell_fraction = min(max(abs(change) / 10, 0.25), 0.6)
            size = round(current_qty * sell_fraction, 6)
            price_target = round(price * 1.001, 2)
            reasoning = f"Negative momentum ({change:.2f}%) suggests trimming exposure."
        else:
            action = Action.HOLD
            size = 0.0
            price_target = None
            confidence = min(confidence, 0.4)
            reasoning = "Muted momentum; maintain current stance."

        confidence = max(0.0, min(confidence, 0.95))

        decision = TradingDecision(
            action=action,
            size=size,
            price=price_target,
            confidence=confidence,
            reasoning=reasoning,
        )

        logger.debug("Mock decision generated: %s", decision)
        return decision

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------
    def get_decision(self, market_data: Dict[str, Any]) -> TradingDecision:
        """Generate a trading decision given current market data."""

        logger.info("Generating trading decision...")

        market_context = self.gather_market_context(market_data)
        logger.debug("Market context:\n%s", market_context)

        if self.provider == "mock":
            logger.debug("Using mock provider; skipping LLM call.")
            decision = self._mock_decision(market_data)
            logger.info(
                "Mock decision generated: action=%s size=%s price=%s confidence=%.2f",
                decision.action.value,
                decision.size,
                decision.price,
                decision.confidence,
            )
            return decision

        prompt = self.craft_prompt(market_context)
        logger.debug("Prompt created (length: %s chars)", len(prompt))

        response = self.call_llm(prompt)
        logger.debug("LLM response: %s", response)

        decision = self.parse_decision(response)
        logger.info(
            "Decision generated: action=%s size=%s price=%s confidence=%.2f",
            decision.action.value,
            decision.size,
            decision.price,
            decision.confidence,
        )
        return decision
