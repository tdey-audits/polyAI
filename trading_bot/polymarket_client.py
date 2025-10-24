"""Polymarket client wrapper using py-clob-client."""

import logging
import os
import time
from typing import Any, Dict, Optional

from py_clob_client.client import ClobClient
from py_clob_client.clob_types import (
    ApiCreds,
    AssetType,
    BalanceAllowanceParams,
    OrderArgs,
)
from py_clob_client.exceptions import PolyException

from trading_bot.ai_agent import Action
from trading_bot.trader import TradingClient

logger = logging.getLogger(__name__)


class PolymarketClient(TradingClient):
    """Trading client implementation for Polymarket using py-clob-client."""

    def __init__(
        self,
        host: str,
        chain_id: int,
        private_key: str,
        api_key: Optional[str] = None,
        api_secret: Optional[str] = None,
        api_passphrase: Optional[str] = None,
    ):
        """
        Initialize Polymarket client.

        Args:
            host: Polymarket CLOB API host URL
            chain_id: Blockchain chain ID (e.g., 137 for Polygon)
            private_key: Private key for signing transactions
            api_key: Optional API key for Level 2 authentication
            api_secret: Optional API secret for Level 2 authentication
            api_passphrase: Optional API passphrase for Level 2 authentication
        """
        self.host = host
        self.chain_id = chain_id
        self.private_key = private_key

        # Initialize client with private key for Level 1 auth
        try:
            self.client = ClobClient(
                host=host,
                chain_id=chain_id,
                key=private_key,
            )
            logger.info("Initialized Polymarket client at %s (chain_id=%s)", host, chain_id)
        except Exception as exc:
            logger.error("Failed to initialize Polymarket client: %s", exc)
            raise

        # Set API credentials if provided
        if api_key and api_secret and api_passphrase:
            try:
                creds = ApiCreds(
                    api_key=api_key,
                    api_secret=api_secret,
                    api_passphrase=api_passphrase,
                )
                self.client.set_api_creds(creds)
                logger.info("Set Level 2 API credentials for Polymarket client")
            except Exception as exc:
                logger.warning("Failed to set API credentials: %s", exc)

        # Cache for positions and prices
        self._position_cache: Dict[str, float] = {}
        self._avg_price_cache: Dict[str, float] = {}
        self._daily_pnl = 0.0

    def get_market_data(self, token_id: str) -> Dict[str, Any]:
        """
        Fetch market data for a given token ID.

        Args:
            token_id: The token ID to fetch market data for

        Returns:
            Dictionary containing market data:
                - order_book: OrderBookSummary with bids and asks
                - midpoint: Mid-market price
                - spread: Bid-ask spread
                - last_trade_price: Last trade price
        """
        try:
            market_data = {}

            # Fetch order book
            try:
                order_book = self.client.get_order_book(token_id)
                bids = []
                for entry in order_book.bids or []:
                    try:
                        bids.append({
                            "price": float(entry.price),
                            "size": float(entry.size),
                        })
                    except (TypeError, ValueError):
                        logger.debug("Skipping malformed bid entry: %s", entry)
                asks = []
                for entry in order_book.asks or []:
                    try:
                        asks.append({
                            "price": float(entry.price),
                            "size": float(entry.size),
                        })
                    except (TypeError, ValueError):
                        logger.debug("Skipping malformed ask entry: %s", entry)
                market_data["order_book"] = {
                    "bids": bids,
                    "asks": asks,
                    "market": order_book.market,
                    "asset_id": order_book.asset_id,
                    "timestamp": order_book.timestamp,
                }
                market_data["best_bid"] = bids[0] if bids else None
                market_data["best_ask"] = asks[0] if asks else None
            except Exception as exc:
                logger.warning("Failed to fetch order book for %s: %s", token_id, exc)
                market_data["order_book"] = None
                market_data["best_bid"] = None
                market_data["best_ask"] = None

            # Fetch midpoint
            try:
                midpoint_response = self.client.get_midpoint(token_id)
                mid_value = midpoint_response.get("mid")
                market_data["midpoint"] = float(mid_value) if mid_value is not None else None
            except Exception as exc:
                logger.warning("Failed to fetch midpoint for %s: %s", token_id, exc)
                market_data["midpoint"] = None

            # Fetch spread
            try:
                spread_response = self.client.get_spread(token_id)
                spread_value = spread_response.get("spread")
                market_data["spread"] = float(spread_value) if spread_value is not None else None
            except Exception as exc:
                logger.warning("Failed to fetch spread for %s: %s", token_id, exc)
                market_data["spread"] = None

            # Fetch last trade price
            try:
                last_trade_response = self.client.get_last_trade_price(token_id)
                price_value = last_trade_response.get("price")
                market_data["last_trade_price"] = float(price_value) if price_value is not None else None
            except Exception as exc:
                logger.warning("Failed to fetch last trade price for %s: %s", token_id, exc)
                market_data["last_trade_price"] = None

            market_data["timestamp"] = time.time()
            logger.info("Fetched market data for token %s", token_id)
            return market_data

        except Exception as exc:
            logger.error("Error fetching market data for %s: %s", token_id, exc, exc_info=True)
            return {}

    def get_usdc_balance(self) -> float:
        """
        Get USDC balance for the authenticated user.

        Returns:
            USDC balance as a float
        """
        try:
            params = BalanceAllowanceParams(
                asset_type=AssetType.COLLATERAL,
            )
            response = self.client.get_balance_allowance(params)
            balance = float(response.get("balance", 0))
            logger.info("USDC balance: %s", balance)
            return balance
        except PolyException as exc:
            logger.error("Polymarket API error fetching USDC balance: %s", exc)
            return 0.0
        except Exception as exc:
            logger.error("Error fetching USDC balance: %s", exc, exc_info=True)
            return 0.0

    def place_order(
        self,
        token_id: str,
        side: str,
        size: float,
        price: Optional[float] = None,
    ) -> Optional[Dict[str, Any]]:
        """
        Place an order on Polymarket.

        Args:
            token_id: The token ID to trade
            side: "BUY" or "SELL"
            size: Size of the order
            price: Optional price for limit orders (None for market orders)

        Returns:
            Order response dictionary or None on failure
        """
        # Validate inputs
        if side not in ["BUY", "SELL"]:
            logger.error("Invalid side: %s. Must be BUY or SELL", side)
            return None

        if size <= 0:
            logger.error("Invalid size: %s. Must be positive", size)
            return None

        if price is not None and (price <= 0 or price >= 1):
            logger.error("Invalid price: %s. Must be between 0 and 1", price)
            return None

        try:
            # Create order arguments
            if price is None:
                # Market order - derive price from order book or midpoint
                derived_price = None
                try:
                    order_book = self.client.get_order_book(token_id)
                    book_entries = (order_book.asks if side == "BUY" else order_book.bids) or []
                    if book_entries:
                        derived_price = float(book_entries[0].price)
                        logger.info(
                            "Using top of book price %s for market order on token %s",
                            derived_price,
                            token_id,
                        )
                except Exception as book_exc:
                    logger.debug("Failed to inspect order book for %s: %s", token_id, book_exc)

                if derived_price is None:
                    try:
                        midpoint_response = self.client.get_midpoint(token_id)
                        mid_value = midpoint_response.get("mid")
                        derived_price = float(mid_value) if mid_value is not None else None
                    except Exception as mid_exc:
                        logger.debug("Failed to fetch midpoint for %s: %s", token_id, mid_exc)

                if derived_price is None:
                    derived_price = 0.5
                    logger.warning(
                        "Defaulting price to 0.5 for market order on token %s due to missing quotes",
                        token_id,
                    )

                price = derived_price

            order_args = OrderArgs(
                token_id=token_id,
                price=price,
                size=size,
                side=side,
                fee_rate_bps=0,
                nonce=int(time.time()),
            )

            # Create and post order
            logger.info("Placing order: %s %s @ %s for token %s", side, size, price, token_id)
            response = self.client.create_and_post_order(order_args)

            logger.info("Order placed successfully: %s", response)

            # Add timestamp and normalize response
            order_result = {
                "timestamp": time.time(),
                "token_id": token_id,
                "side": side,
                "size": size,
                "price": price,
                "response": response,
            }
            return order_result

        except PolyException as exc:
            logger.error("Polymarket API error placing order: %s", exc, exc_info=True)
            return None
        except Exception as exc:
            logger.error("Error placing order: %s", exc, exc_info=True)
            return None

    # TradingClient interface implementation

    def get_position(self, symbol: str) -> float:
        """
        Get current position for a symbol (token ID).

        Args:
            symbol: Token ID

        Returns:
            Current position size
        """
        # For Polymarket, positions are tracked separately
        # This is a simplified implementation
        return self._position_cache.get(symbol, 0.0)

    def get_average_price(self, symbol: str) -> Optional[float]:
        """
        Get average entry price for a position.

        Args:
            symbol: Token ID

        Returns:
            Average entry price or None
        """
        return self._avg_price_cache.get(symbol)

    def get_daily_pnl(self) -> float:
        """
        Get daily profit and loss.

        Returns:
            Daily PnL as a float
        """
        # This is a simplified implementation
        # In a real system, this would track actual PnL from trades
        return self._daily_pnl

    def get_balance(self) -> float:
        """
        Get USDC balance.

        Returns:
            USDC balance as a float
        """
        return self.get_usdc_balance()

    def execute_trade(
        self,
        symbol: str,
        action: Action,
        size: float,
        price: Optional[float],
    ) -> Dict[str, Any]:
        """
        Execute a trade on Polymarket.

        Args:
            symbol: Token ID to trade
            action: BUY, SELL, or HOLD
            size: Size of the trade
            price: Optional price for limit orders

        Returns:
            Trade execution report dictionary
        """
        if action == Action.HOLD:
            logger.info("Action is HOLD, no trade executed")
            return {
                "status": "skipped",
                "reason": "hold_action",
                "symbol": symbol,
            }

        # Map action to side
        side = "BUY" if action == Action.BUY else "SELL"

        # Place the order
        result = self.place_order(
            token_id=symbol,
            side=side,
            size=size,
            price=price,
        )

        if result is None:
            return {
                "status": "failed",
                "symbol": symbol,
                "action": action.value,
                "size": size,
                "price": price,
            }

        # Update position cache
        current_position = self._position_cache.get(symbol, 0.0)
        if action == Action.BUY:
            new_position = current_position + size
            # Update average price
            current_avg = self._avg_price_cache.get(symbol, 0.0)
            actual_price = price if price is not None else 0.5
            if current_position == 0:
                self._avg_price_cache[symbol] = actual_price
            else:
                total_cost = current_position * current_avg + size * actual_price
                self._avg_price_cache[symbol] = total_cost / new_position
            self._position_cache[symbol] = new_position
        elif action == Action.SELL:
            new_position = current_position - size
            self._position_cache[symbol] = new_position
            # Calculate realized PnL
            if symbol in self._avg_price_cache:
                avg_price = self._avg_price_cache[symbol]
                actual_price = price if price is not None else 0.5
                realized_pnl = (actual_price - avg_price) * size
                self._daily_pnl += realized_pnl
            if new_position <= 0:
                self._avg_price_cache[symbol] = 0.0
                self._position_cache[symbol] = 0.0

        return {
            "status": "success",
            "symbol": symbol,
            "action": action.value,
            "size": size,
            "price": price,
            "position": self._position_cache.get(symbol, 0.0),
            "avg_price": self._avg_price_cache.get(symbol, 0.0),
            "daily_pnl": self._daily_pnl,
            "order_response": result,
        }


def create_polymarket_client_from_env() -> PolymarketClient:
    """
    Create a Polymarket client from environment variables.

    Required environment variables:
        - POLYMARKET_HOST: Polymarket CLOB API host URL
        - POLYMARKET_CHAIN_ID: Blockchain chain ID (e.g., 137 for Polygon)
        - POLYMARKET_PRIVATE_KEY: Private key for signing transactions

    Optional environment variables:
        - POLYMARKET_API_KEY: API key for Level 2 authentication
        - POLYMARKET_API_SECRET: API secret for Level 2 authentication
        - POLYMARKET_API_PASSPHRASE: API passphrase for Level 2 authentication

    Returns:
        Initialized PolymarketClient

    Raises:
        ValueError: If required environment variables are missing
    """
    host = os.getenv("POLYMARKET_HOST")
    chain_id_str = os.getenv("POLYMARKET_CHAIN_ID")
    private_key = os.getenv("POLYMARKET_PRIVATE_KEY")

    if not host:
        raise ValueError("POLYMARKET_HOST environment variable is required")
    if not chain_id_str:
        raise ValueError("POLYMARKET_CHAIN_ID environment variable is required")
    if not private_key:
        raise ValueError("POLYMARKET_PRIVATE_KEY environment variable is required")

    try:
        chain_id = int(chain_id_str)
    except ValueError as exc:
        raise ValueError(f"POLYMARKET_CHAIN_ID must be an integer: {chain_id_str}") from exc

    api_key = os.getenv("POLYMARKET_API_KEY")
    api_secret = os.getenv("POLYMARKET_API_SECRET")
    api_passphrase = os.getenv("POLYMARKET_API_PASSPHRASE")

    return PolymarketClient(
        host=host,
        chain_id=chain_id,
        private_key=private_key,
        api_key=api_key,
        api_secret=api_secret,
        api_passphrase=api_passphrase,
    )
