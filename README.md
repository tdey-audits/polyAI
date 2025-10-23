# AI Trading Bot

An AI-powered trading bot that uses LLM providers (OpenAI/Anthropic) to make trading decisions with comprehensive risk management.

## Features

### AI Decision Engine (`trading_bot/ai_agent.py`)
- Gathers market context from various data sources
- Crafts prompts for LLM providers
- Supports OpenAI, Anthropic, and Mock (heuristic) mode
- Parses structured trading decisions with:
  - Action (buy/sell/hold)
  - Size (quantity to trade)
  - Price (target price or market order)
  - Confidence level (0.0-1.0)
  - Reasoning for the decision
- **Mock Mode**: When no API key is provided, uses a simple heuristic strategy based on price momentum

### Risk Management (`trading_bot/trader.py`)
- Enforces multiple safety limits:
  - **Max Position**: Limits the maximum position size
  - **Daily Loss Limit**: Stops trading if daily loss exceeds threshold
  - **Balance Threshold**: Requires minimum balance to continue trading
  - **Rate Limiting**: Maximum trades per hour
  - **Manual Kill Switch**: Environment or file-based emergency stop mechanism
- Logs all trading actions and decisions
- Validates decisions before execution

### Trading Loop (`main.py`)
- Runs every 60 seconds (configurable)
- Orchestrates the complete trading cycle:
  1. Fetch market data
  2. Request AI decision
  3. Execute trade (if risk limits allow)
  4. Handle errors gracefully
  5. Respect stop conditions
- Graceful shutdown on SIGINT/SIGTERM

## Installation

```bash
pip install -r requirements.txt
```

## Configuration

Configure the bot using environment variables:

```bash
# LLM Provider Configuration
export LLM_PROVIDER=openai          # or 'anthropic'
export LLM_API_KEY=your_api_key
export LLM_MODEL=gpt-4              # optional, defaults per provider

# Trading Configuration
export TRADING_SYMBOL=BTC/USD

# Risk Limits
export MAX_POSITION=1.0             # Maximum position size
export MAX_DAILY_LOSS=1000.0        # Maximum daily loss in dollars
export MIN_BALANCE=1000.0           # Minimum balance required
export MAX_TRADES_PER_HOUR=10       # Rate limit

# Loop Configuration
export LOOP_INTERVAL=60             # Seconds between iterations
export MAX_ITERATIONS=0             # Max iterations (0 = infinite)

# Kill Switch
export TRADING_KILL_SWITCH=0        # Set to 1/true/on to halt trading
export KILL_SWITCH_FILE=            # Path to file-based kill switch
```

### Mock Mode

Run without an LLM API by omitting the `LLM_API_KEY` or setting `LLM_PROVIDER=mock`:

```bash
export LLM_PROVIDER=mock
python main.py
```

In mock mode, the bot uses a simple momentum-based heuristic strategy instead of AI decisions.


## Usage

```bash
python main.py
```

The bot will:
1. Initialize the AI agent with the configured provider
2. Set up risk limits and trading client
3. Enter the main trading loop
4. Log all activities to `trading_bot.log` and console

## Architecture

```
┌─────────────────┐
│   main.py       │
│  Trading Loop   │
└────────┬────────┘
         │
         ├──> Fetch Market Data
         │
         ├──> ┌──────────────────┐
         │    │  ai_agent.py     │
         │    │  AI Decision     │
         │    │  Engine          │
         │    └──────────────────┘
         │         │
         │         ├──> Gather Context
         │         ├──> Craft Prompt
         │         ├──> Call LLM
         │         └──> Parse Decision
         │
         └──> ┌──────────────────┐
              │  trader.py       │
              │  Risk Manager    │
              │  & Executor      │
              └──────────────────┘
                   │
                   ├──> Check Kill Switch
                   ├──> Check Rate Limit
                   ├──> Check Position Limit
                   ├──> Check Daily Loss
                   ├──> Check Balance
                   └──> Execute Trade
```

## Safety Features

1. **Kill Switch**: Manual emergency stop via callable function
2. **Position Limits**: Prevents excessive exposure
3. **Loss Limits**: Stops trading after reaching daily loss threshold
4. **Rate Limiting**: Prevents overtrading
5. **Balance Protection**: Maintains minimum account balance
6. **Error Handling**: Continues operation after non-fatal errors
7. **Graceful Shutdown**: Handles interrupts properly

## Extending the Bot

### Custom Trading Client

Implement the `TradingClient` interface to connect to real exchanges:

```python
from trading_bot.trader import TradingClient

class MyExchangeClient(TradingClient):
    def get_position(self, symbol: str) -> float:
        # Implement exchange API call
        pass
    
    def get_daily_pnl(self) -> float:
        # Calculate P&L
        pass
    
    # Implement other required methods...
```

### Polymarket Integration

The `trading_bot.polymarket_client.PolymarketClient` wraps the official
[`py-clob-client`](https://github.com/Polymarket/py-clob-client) SDK and can be
instantiated from environment variables:

```python
from trading_bot.polymarket_client import create_polymarket_client_from_env

polymarket_client = create_polymarket_client_from_env()
```

Configure the following variables to enable the client:

- `POLYMARKET_HOST` – CLOB base URL (default `https://clob.polymarket.com`)
- `POLYMARKET_CHAIN_ID` – Chain ID (Polygon mainnet = `137`)
- `POLYMARKET_PRIVATE_KEY` – Hex-encoded private key for signing orders
- `POLYMARKET_API_KEY`, `POLYMARKET_API_SECRET`, `POLYMARKET_API_PASSPHRASE` – Optional Level 2 API credentials

The wrapper offers helpers to:

- Fetch normalized market data (order book, midpoint, spread, last price)
- Retrieve USDC balances for the connected wallet
- Submit validated buy/sell orders with structured execution reports
- Handle network/SDK exceptions gracefully with detailed logging

### Custom Market Data

Override `_fetch_market_data()` in `TradingBot` to fetch real market data:

```python
def _fetch_market_data(self) -> Dict[str, Any]:
    # Fetch from exchange API
    return {
        "symbol": self.symbol,
        "current_price": exchange.get_price(self.symbol),
        "volume": exchange.get_volume(self.symbol),
        # Add more data...
    }
```

## Logging

All activities are logged to:
- Console (INFO level and above)
- `trading_bot.log` file (all levels)

Log format: `timestamp - logger_name - level - message`

## License

MIT
