# Polymarket AI Trading Agent

A comprehensive autonomous trading agent for Polymarket prediction markets powered by Large Language Models (LLMs). This agent monitors specified markets, makes intelligent trading decisions using GPT-4 or Claude, and executes trades while enforcing robust safety controls.

## Table of Contents

1. [Project Overview](#1-project-overview)
2. [File Structure & Purpose](#2-file-structure--purpose)
3. [Prerequisites](#3-prerequisites)
4. [Installation & Setup](#4-installation--setup)
5. [Wallet & Funding](#5-wallet--funding-critical)
6. [Configuration Details](#6-configuration-details)
7. [How the Agent Works](#7-how-the-agent-works)
8. [AI Decision Engine Deep Dive](#8-ai-decision-engine-deep-dive)
9. [Trading Logic Details](#9-trading-logic-details)
10. [Safety Mechanisms](#10-safety-mechanisms)
11. [Running the Agent](#11-running-the-agent)
12. [Monitoring & Logs](#12-monitoring--logs)
13. [Testing & Validation](#13-testing--validation)
14. [Troubleshooting](#14-troubleshooting)
15. [Security Best Practices](#15-security-best-practices)
16. [FAQ](#16-faq)
17. [Limitations & Disclaimers](#17-limitations--disclaimers)
18. [Future Enhancements](#18-future-enhancements)

---

## 1. Project Overview

### What the Agent Does

This agent autonomously trades on Polymarket prediction markets by:
- **Monitoring** selected prediction markets in real-time
- **Analyzing** market conditions using AI (GPT-4, Claude, or custom logic)
- **Deciding** when to buy, sell, or hold positions based on market data
- **Executing** trades on the Polymarket CLOB (Central Limit Order Book)
- **Managing** risk with configurable safety limits and kill switches

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         main.py                                 │
│                   (Orchestration Layer)                         │
│  - Main execution loop                                          │
│  - Signal handling (SIGINT/SIGTERM)                             │
│  - Error recovery                                               │
└───────────────┬─────────────────────────────────────────────────┘
                │
                ├──> trading_agent/config.py
                │    - Load environment variables
                │    - Configuration management
                │    - Logging setup
                │    - Kill switch creation
                │
                ├──> trading_agent/polymarket_client.py
                │    - Polymarket API wrapper
                │    - Market data fetching
                │    - Order submission
                │    - Connection management
                │
                ├──> trading_agent/ai_agent.py
                │    - LLM integration (OpenAI/Anthropic)
                │    - Decision-making logic
                │    - Prompt engineering
                │    - Response parsing
                │
                └──> trading_agent/trader.py
                     - Trade execution coordination
                     - Risk management checks
                     - Position management
                     - Safety enforcement
                     
┌─────────────────────────────────────────────────────────────────┐
│                     External Services                           │
├─────────────────────────────────────────────────────────────────┤
│  Polymarket CLOB API  │  OpenAI API  │  Anthropic API          │
│  (Polygon Network)    │  (GPT-4)     │  (Claude)               │
└─────────────────────────────────────────────────────────────────┘
```

### Key Features and Capabilities

- **Multi-LLM Support**: Works with OpenAI (GPT-4), Anthropic (Claude), or mock strategies
- **Robust Risk Management**: Position limits, daily loss caps, trade rate limiting
- **Dry-Run Mode**: Test strategies without risking real funds
- **Kill Switch**: Emergency stop mechanisms (env variable or file-based)
- **Comprehensive Logging**: Detailed logs for monitoring and debugging
- **Configurable**: All parameters adjustable via environment variables
- **Production-Ready**: Signal handling, graceful shutdown, error recovery

### Limitations and Risks

⚠️ **IMPORTANT**: This is experimental software with significant risks:

- **Financial Loss**: Automated trading can result in substantial losses
- **Market Risk**: Prediction markets are volatile and unpredictable
- **AI Limitations**: LLMs may make irrational or biased decisions
- **Technical Risk**: API failures, network issues, or bugs can cause losses
- **No Guarantees**: Past performance does not indicate future results
- **Regulatory Risk**: Ensure compliance with local laws and regulations
- **Limited Features**: This is an MVP - lacks advanced portfolio management, stop-losses, etc.

**Use at your own risk. Only invest what you can afford to lose.**

---

## 2. File Structure & Purpose

### Core Files

#### `main.py`
**Purpose**: Main execution loop and orchestration

- Initializes all components (config, client, agent, trader)
- Runs the main trading cycle in a continuous loop
- Handles operating system signals (Ctrl+C, SIGTERM) for graceful shutdown
- Implements error recovery and exception handling
- Controls iteration limits and sleep intervals
- Logs high-level execution flow

**Key Functions**:
- `TradingAgentRunner.run()`: Main loop that coordinates trading cycles
- `_signal_handler()`: Handles shutdown signals gracefully

#### `trading_agent/config.py`
**Purpose**: Centralized configuration management

- Defines `Settings` dataclass with all configuration parameters
- Loads environment variables from `.env` file
- Sets up centralized logging (file + console)
- Creates kill switch functions for emergency stops
- Provides default values for all settings
- Validates and normalizes configuration

**Key Functions**:
- `load_settings()`: Loads all configuration from environment
- `setup_logging()`: Configures logging handlers and formatters
- `create_kill_switch()`: Creates callable kill switch checker

#### `trading_agent/polymarket_client.py`
**Purpose**: Polymarket API wrapper and connection management

- Wraps `py-clob-client` for easier integration
- Manages connection to Polymarket CLOB API
- Fetches real-time market data (prices, volume, order book)
- Submits buy/sell orders to the exchange
- Handles API errors and provides fallback stub data
- Supports both real and simulated trading

**Key Classes**:
- `PolymarketClient`: Main client wrapper
- `OrderResult`: Data class for order execution results

**Key Methods**:
- `fetch_market_snapshot()`: Gets current market data
- `submit_order()`: Places orders on Polymarket

#### `trading_agent/ai_agent.py`
**Purpose**: AI decision-making engine

- Integrates with OpenAI (GPT-4) or Anthropic (Claude)
- Constructs prompts with market context
- Sends requests to LLM APIs
- Parses JSON responses into structured decisions
- Provides mock decision logic for testing
- Handles API errors gracefully

**Key Classes**:
- `AIAgent`: Main AI decision engine
- `TradingDecision`: Structured decision output
- `Action`: Enum for BUY/SELL/HOLD

**Key Methods**:
- `get_decision()`: Main entry point for decisions
- `_get_openai_decision()`: OpenAI integration
- `_get_anthropic_decision()`: Anthropic integration
- `_get_mock_decision()`: Heuristic fallback
- `_build_prompt()`: Constructs LLM prompts
- `_parse_decision()`: Parses LLM JSON responses

#### `trading_agent/trader.py`
**Purpose**: Trade execution and risk management

- Coordinates between market data, AI decisions, and order execution
- Enforces all safety checks before executing trades
- Tracks trade history for rate limiting
- Accumulates daily losses
- Respects kill switch signals
- Manages dry-run vs live trading modes

**Key Classes**:
- `Trader`: Main trading coordinator
- `TradeContext`: Result of each trading cycle

**Key Methods**:
- `run_cycle()`: Executes one complete trading cycle
- `_should_execute()`: Checks if trade should proceed
- `_within_rate_limit()`: Enforces trade frequency limits
- `_within_size_limit()`: Checks position size
- `_within_notional_limit()`: Checks trade value
- `_within_loss_limit()`: Checks daily loss threshold
- `_execute()`: Executes the trade

### Configuration Files

#### `.env`
**Purpose**: Store sensitive credentials and configuration

**CRITICAL**: Never commit this file to version control!

Contains:
- Private keys for Polymarket wallet
- API keys for LLM providers
- Trading limits and safety parameters
- Market selection
- Operational settings

See [Configuration Details](#6-configuration-details) for all parameters.

#### `.env.example`
**Purpose**: Template for creating `.env` file

- Documents all available environment variables
- Provides safe default values
- Shows expected formats
- Safe to commit to version control

#### `requirements.txt`
**Purpose**: Python package dependencies

Contains:
- `py-clob-client>=0.28.0`: Polymarket CLOB client
- `python-dotenv>=1.0.0`: Environment variable loading
- `openai>=1.0.0`: OpenAI API client
- `anthropic>=0.18.0`: Anthropic API client

---

## 3. Prerequisites

### System Requirements

- **Operating System**: Linux, macOS, or Windows with WSL
- **Python**: Version 3.9 or higher (3.10+ recommended)
- **RAM**: Minimum 2GB available
- **Disk Space**: 1GB for dependencies and logs
- **Network**: Stable internet connection with low latency

### Required Accounts and Access

#### 1. Polymarket Account
- Sign up at [polymarket.com](https://polymarket.com)
- Complete KYC verification (if required)
- Familiarize yourself with the platform

#### 2. Polygon Wallet
- Need a wallet on Polygon (formerly Matic) network
- Wallet must hold USDC for trading
- Can use MetaMask, Phantom, or generate new wallet
- You'll need the private key for the agent

#### 3. LLM API Access
Choose one or both:

**Option A: OpenAI**
- Create account at [platform.openai.com](https://platform.openai.com)
- Add payment method
- Generate API key
- Recommended model: `gpt-4` or `gpt-4o-mini`
- Cost: ~$0.01-0.03 per trading decision

**Option B: Anthropic**
- Create account at [console.anthropic.com](https://console.anthropic.com)
- Add payment method
- Generate API key
- Recommended model: `claude-3-sonnet-20240229`
- Cost: ~$0.003-0.015 per trading decision

**Option C: Mock Mode (Testing)**
- No API key required
- Uses simple heuristic logic
- Good for initial testing

### Technical Skills

**Required**:
- Basic command line/terminal usage
- Understanding of environment variables
- Basic Python knowledge (for customization)

**Recommended**:
- Understanding of prediction markets
- Basic cryptocurrency/blockchain knowledge
- Risk management principles
- API debugging skills

---

## 4. Installation & Setup

### Step 1: Clone or Download Repository

```bash
git clone <repository-url>
cd polymarket-trading-agent
```

### Step 2: Set Up Python Virtual Environment

**On Linux/macOS**:
```bash
python3 -m venv .venv
source .venv/bin/activate
```

**On Windows**:
```bash
python -m venv .venv
.venv\Scripts\activate
```

You should see `(.venv)` in your terminal prompt.

### Step 3: Upgrade pip

```bash
pip install --upgrade pip
```

### Step 4: Install Dependencies

```bash
pip install -r requirements.txt
```

This will install:
- Polymarket CLOB client
- OpenAI Python library
- Anthropic Python library
- Python dotenv for configuration

### Step 5: Create Configuration File

```bash
cp .env.example .env
```

Now edit `.env` with your preferred text editor. See [Configuration Details](#6-configuration-details) for all parameters.

### Step 6: Verify Installation

```bash
python main.py
```

With default settings (dry-run mode, no credentials), you should see:
```
2024-XX-XX XX:XX:XX - __main__ - INFO - Starting trading agent with market_id=example-market-id
2024-XX-XX XX:XX:XX - __main__ - INFO - Dry-run mode: True
2024-XX-XX XX:XX:XX - trading_agent.ai_agent - INFO - Initialized AI agent with provider: mock
```

Press Ctrl+C to stop.

✅ **Installation complete!** Proceed to wallet setup and configuration.

---

## 5. Wallet & Funding (CRITICAL)

This section explains how to set up and fund your trading wallet.

### Understanding Polymarket Wallets

**Key Facts**:
- Polymarket operates on the **Polygon blockchain** (Layer 2 Ethereum)
- Trading currency is **USDC** (USD Coin stablecoin)
- You need a wallet's **private key** for the agent to trade
- Agent creates and signs transactions using this private key
- Polygon uses low gas fees (~$0.01 per transaction)

### Option A: Create a New Wallet (Recommended for Agent)

#### Generate New Wallet Using Python

Create a file `generate_wallet.py`:

```python
from eth_account import Account
import secrets

# Generate random private key
priv = secrets.token_hex(32)
private_key = "0x" + priv
acct = Account.from_key(private_key)

print("=" * 60)
print("NEW WALLET GENERATED")
print("=" * 60)
print(f"Address: {acct.address}")
print(f"Private Key: {private_key}")
print("=" * 60)
print("IMPORTANT: Save the private key securely!")
print("Anyone with this key can access your funds.")
print("=" * 60)
```

Install web3 if needed: `pip install web3`

Run: `python generate_wallet.py`

**Save the private key securely!** You'll add it to `.env`.

### Option B: Export from Existing Wallet (MetaMask)

If you want to use an existing Polygon wallet:

#### Exporting from MetaMask

1. Open MetaMask
2. Click account menu (top right)
3. Select "Account Details"
4. Click "Show Private Key"
5. Enter MetaMask password
6. Copy the private key (starts with `0x`)

⚠️ **Security Warning**: Use a dedicated wallet for the agent, not your main wallet!

### Adding Private Key to Configuration

Edit `.env`:

```bash
POLYMARKET_PRIVATE_KEY=0x1234567890abcdef...  # Your private key here
```

**Double-check**: Private key should start with `0x` and be 66 characters total.

### Getting Your Wallet Address

The agent logs the wallet address on startup. You can also derive it:

```python
from eth_account import Account
private_key = "0x..."  # Your private key
account = Account.from_key(private_key)
print(f"Wallet address: {account.address}")
```

### Funding Your Agent Wallet

#### Step 1: Acquire USDC on Polygon

**Option A: Bridge from Ethereum or Other Chains**

Use a bridge service to transfer USDC to Polygon:
- [Polygon Bridge](https://wallet.polygon.technology/bridge) (Official)
- [Hop Protocol](https://hop.exchange/)
- [Across Protocol](https://across.to/)

**Option B: Buy USDC Directly on Polygon**

- Use centralized exchanges that support Polygon withdrawals:
  - Binance (withdraw USDC on Polygon network)
  - Crypto.com
  - OKX
- Send directly to your wallet address on Polygon network

**Option C: On-Ramp Services**

- [Transak](https://transak.com/) - Buy crypto with credit card
- [MoonPay](https://www.moonpay.com/) - Direct fiat to Polygon
- Usually higher fees but convenient

#### Step 2: Send USDC to Agent Wallet

1. Copy your agent's wallet address
2. In your source wallet/exchange:
   - Select USDC as the token
   - **IMPORTANT**: Select "Polygon" or "Matic" network
   - Paste agent wallet address
   - Enter amount
3. Confirm transaction
4. Wait for confirmation (usually 1-5 minutes)

#### Step 3: Verify Balance

Check your balance on [PolygonScan](https://polygonscan.com/):
- Visit `https://polygonscan.com/address/<your-wallet-address>`
- Should see USDC balance under tokens

### Recommended Starting Amounts

For testing and initial trading:
- **Testing/Learning**: $50-100 USDC
- **Conservative Trading**: $200-500 USDC
- **Active Trading**: $1,000+ USDC

**Start small!** You can always add more funds later.

### Checking Balance from Agent

The agent doesn't automatically check balance yet (feature planned). To check manually:

```python
from py_clob_client.client import ClobClient

client = ClobClient(
    host="https://clob.polymarket.com",
    key="0x...",  # Your private key
    chain_id=137
)

# Get balance
balance = client.get_balance()  # Returns USDC balance
print(f"USDC Balance: ${balance}")
```

### Withdrawing Funds

To withdraw USDC from the agent wallet:

1. Import the private key into MetaMask (see Option B reversed)
2. Or use a script:

```python
from web3 import Web3
from eth_account import Account

# Configuration
w3 = Web3(Web3.HTTPProvider('https://polygon-rpc.com'))
private_key = "0x..."  # Agent's private key
account = Account.from_key(private_key)
recipient = "0x..."  # Your destination address

# USDC contract on Polygon
usdc_address = "0x2791Bca1f2de4661ED88A30C99A7a9449Aa84174"
usdc_abi = [
    {
        "constant": False,
        "inputs": [
            {"name": "_to", "type": "address"},
            {"name": "_value", "type": "uint256"}
        ],
        "name": "transfer",
        "outputs": [{"name": "", "type": "bool"}],
        "type": "function"
    }
]

usdc = w3.eth.contract(address=usdc_address, abi=usdc_abi)

# Send USDC
amount = w3.to_wei(100, 'mwei')  # 100 USDC (6 decimals)
tx = usdc.functions.transfer(recipient, amount).build_transaction({
    'from': account.address,
    'nonce': w3.eth.get_transaction_count(account.address),
    'gas': 100000,
    'gasPrice': w3.eth.gas_price
})

signed = account.sign_transaction(tx)
tx_hash = w3.eth.send_raw_transaction(signed.rawTransaction)
print(f"Transaction: https://polygonscan.com/tx/{tx_hash.hex()}")
```

### Emergency Fund Recovery

If you lose access to the agent but have the private key:
1. Import private key into MetaMask
2. Switch MetaMask to Polygon network
3. Send funds to a safe address

**BACKUP YOUR PRIVATE KEY!** Store it securely offline.

---

## 6. Configuration Details

All configuration is managed through environment variables in the `.env` file.

### LLM Configuration

```bash
# Choose: "openai", "anthropic", or "mock"
LLM_PROVIDER=openai

# Generic API key (can be used for either provider)
LLM_API_KEY=sk-...

# Provider-specific keys (optional if LLM_API_KEY is set)
OPENAI_API_KEY=sk-proj-...
ANTHROPIC_API_KEY=sk-ant-...

# Model to use (optional, defaults to gpt-4 or claude-3-sonnet)
LLM_MODEL=gpt-4o-mini
```

**Recommended Models**:
- OpenAI: `gpt-4`, `gpt-4o`, `gpt-4o-mini` (cheaper)
- Anthropic: `claude-3-sonnet-20240229`, `claude-3-opus-20240229`

**Cost Considerations**:
- `gpt-4o-mini`: ~$0.01 per decision
- `gpt-4`: ~$0.03 per decision
- `claude-3-sonnet`: ~$0.015 per decision

### Polymarket Credentials

```bash
# REQUIRED: Your wallet's private key (starts with 0x)
POLYMARKET_PRIVATE_KEY=0x1234567890abcdef...

# OPTIONAL: Advanced API credentials (most users don't need these)
POLYMARKET_API_KEY=
POLYMARKET_API_SECRET=
POLYMARKET_API_PASSPHRASE=

# API endpoint (usually don't change)
POLYMARKET_HOST=https://clob.polymarket.com

# Polygon chain ID (don't change)
POLYMARKET_CHAIN_ID=137
```

### Market Selection

```bash
# Market ID to trade (find on Polymarket)
MARKET_ID=21742633143463906290569050155826241533067272736897614950488156847949938836455
```

**How to Find Market IDs**:

1. Visit [polymarket.com](https://polymarket.com)
2. Browse markets or search
3. Click on a market
4. Look in the URL: `polymarket.com/event/<slug>?tid=<MARKET_ID>`
5. Or use Polymarket API to search markets

**Tip**: Start with liquid, popular markets for better execution.

### Trading Mode

```bash
# Safety mode: "true" = no real trades, "false" = live trading
DRY_RUN=true
```

**Always start with `DRY_RUN=true`!** Only set to `false` after thorough testing.

### Safety Limits

```bash
# Maximum position size (in contracts)
MAX_POSITION=1.0

# Maximum dollar value per trade
MAX_NOTIONAL_PER_TRADE=100.0

# Maximum daily loss before agent stops trading
MAX_DAILY_LOSS=500.0

# Minimum wallet balance to maintain (not enforced yet)
MIN_BALANCE=1000.0

# Maximum number of trades per hour
MAX_TRADES_PER_HOUR=10
```

**Customizing Limits**:

**Conservative Profile**:
```bash
MAX_POSITION=0.5
MAX_NOTIONAL_PER_TRADE=50.0
MAX_DAILY_LOSS=200.0
MAX_TRADES_PER_HOUR=5
```

**Aggressive Profile**:
```bash
MAX_POSITION=5.0
MAX_NOTIONAL_PER_TRADE=500.0
MAX_DAILY_LOSS=2000.0
MAX_TRADES_PER_HOUR=20
```

### Loop Configuration

```bash
# Seconds between each trading cycle
LOOP_INTERVAL=60

# Maximum iterations (0 = unlimited)
MAX_ITERATIONS=0
```

**Recommendations**:
- `LOOP_INTERVAL=60`: Standard for most markets
- `LOOP_INTERVAL=300`: For slower, less volatile markets
- `LOOP_INTERVAL=30`: For very active trading (higher LLM costs)

### Logging

```bash
# Log level: DEBUG, INFO, WARNING, ERROR
LOG_LEVEL=INFO

# Log file path
LOG_FILE=trading_agent.log
```

**For Debugging**: Set `LOG_LEVEL=DEBUG` to see detailed information.

### Kill Switch (Emergency Stop)

```bash
# Set to 1 to immediately stop trading
TRADING_KILL_SWITCH=0

# Or specify a file path - if file contains "1", "true", "halt", or "stop", agent stops
KILL_SWITCH_FILE=/path/to/killswitch.txt
```

**Emergency Stop via File**:
```bash
# Enable trading
echo "0" > killswitch.txt

# Emergency stop
echo "1" > killswitch.txt
```

---

## 7. How the Agent Works

### Detailed Flow Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                    AGENT STARTUP                                │
├─────────────────────────────────────────────────────────────────┤
│ 1. Load .env configuration                                      │
│ 2. Set up logging (console + file)                              │
│ 3. Initialize PolymarketClient with credentials                 │
│ 4. Initialize AIAgent with LLM credentials                      │
│ 5. Initialize Trader with settings                              │
│ 6. Validate configuration                                       │
└───────────────┬─────────────────────────────────────────────────┘
                │
                ▼
┌─────────────────────────────────────────────────────────────────┐
│              MAIN TRADING LOOP (Every 60s)                      │
└─────────────────────────────────────────────────────────────────┘
                │
                ▼
        ┌───────────────┐
        │ Check Kill    │──── YES ──> Skip cycle, wait
        │ Switch        │
        └───────┬───────┘
                │ NO
                ▼
        ┌───────────────────────────┐
        │ Fetch Market Snapshot     │
        │ - Current price           │
        │ - Bid/ask                 │
        │ - Volume                  │
        │ - Order book (if avail)   │
        └───────┬───────────────────┘
                │
                ▼
        ┌───────────────────────────┐
        │ AI Decision Making        │
        │ 1. Build prompt with data │
        │ 2. Send to LLM            │
        │ 3. Receive JSON response  │
        │ 4. Parse decision         │
        │    - action: BUY/SELL/HOLD│
        │    - size: float          │
        │    - price: float or null │
        │    - confidence: 0-1      │
        │    - reasoning: string    │
        └───────┬───────────────────┘
                │
                ▼
        ┌───────────────┐
        │ Action =      │──── YES ──> Log and skip
        │ HOLD?         │
        └───────┬───────┘
                │ NO (BUY or SELL)
                ▼
        ┌───────────────────────────┐
        │ Risk Checks               │
        │ ✓ Rate limit OK?          │
        │ ✓ Position size OK?       │
        │ ✓ Notional value OK?      │
        │ ✓ Daily loss OK?          │
        └───────┬───────────────────┘
                │
        ┌───────┴───────┐
        │               │
     FAIL            PASS
        │               │
        ▼               ▼
    Log & Skip   ┌──────────────┐
                 │ Dry-Run      │
                 │ Mode?        │
                 └───┬──────┬───┘
                     │      │
                   YES     NO
                     │      │
                     ▼      ▼
            ┌─────────┐  ┌──────────────────┐
            │ Simulate│  │ Execute Real     │
            │ Trade   │  │ Trade via        │
            │         │  │ Polymarket API   │
            └─────────┘  └──────────────────┘
                     │      │
                     └───┬──┘
                         │
                         ▼
                ┌────────────────┐
                │ Log Result     │
                │ Update Metrics │
                └────────┬───────┘
                         │
                         ▼
                ┌────────────────┐
                │ Sleep for      │
                │ LOOP_INTERVAL  │
                └────────┬───────┘
                         │
                         └──> (Back to top of loop)
```

### Detailed Step-by-Step Explanation

#### a) Initialization Phase

When you run `python main.py`:

1. **Configuration Loading** (`config.py`):
   - Reads `.env` file
   - Validates environment variables
   - Sets defaults for missing values
   - Creates `Settings` object

2. **Logging Setup**:
   - Creates log file (`trading_agent.log`)
   - Configures console output
   - Sets log level (INFO, DEBUG, etc.)

3. **Client Initialization** (`polymarket_client.py`):
   - Creates connection to Polymarket CLOB
   - Validates private key format
   - Tests API connectivity
   - Logs wallet address

4. **AI Agent Initialization** (`ai_agent.py`):
   - Validates LLM API keys
   - Selects provider (OpenAI/Anthropic/Mock)
   - Tests API connection (first call)
   - Logs selected model

5. **Trader Initialization** (`trader.py`):
   - Creates kill switch checker
   - Initializes rate limit tracking
   - Resets loss accumulator
   - Prepares for first cycle

#### b) Market Monitoring Loop

Every `LOOP_INTERVAL` seconds (default 60):

1. **Kill Switch Check**:
   - Checks `TRADING_KILL_SWITCH` environment variable
   - Checks `KILL_SWITCH_FILE` if specified
   - If activated, skips trading and continues monitoring

2. **Fetch Market Data**:
   - Calls `PolymarketClient.fetch_market_snapshot()`
   - Retrieves from Polymarket CLOB API:
     - Current market price
     - Best bid and ask prices
     - 24-hour volume
     - Order book depth
   - Returns dictionary with market state
   - Falls back to stub data if API fails

#### c) AI Decision Making

3. **Prompt Construction**:
   - `AIAgent._build_prompt()` creates prompt
   - Includes market data (price, volume, spreads)
   - Instructs LLM to return JSON format
   - Emphasizes risk management

4. **LLM API Call**:
   - **OpenAI Path**: Uses `openai.chat.completions.create()`
   - **Anthropic Path**: Uses `anthropic.messages.create()`
   - Sends market context
   - Waits for response (usually 1-3 seconds)

5. **Response Parsing**:
   - Extracts JSON from LLM response
   - Parses into `TradingDecision` object
   - Validates decision structure
   - Logs confidence and reasoning

Example Decision:
```json
{
  "action": "buy",
  "size": 0.5,
  "price": 0.45,
  "confidence": 0.75,
  "reasoning": "Market underpricing event probability based on recent news"
}
```

#### d) Trade Execution

6. **Decision Validation**:
   - If `action == "hold"`: Skip to next cycle
   - If `size <= 0`: Skip execution

7. **Safety Checks** (all must pass):

   **Rate Limit Check**:
   - Counts trades in last hour
   - Compares to `MAX_TRADES_PER_HOUR`
   - Prevents spam trading

   **Position Size Check**:
   - Compares `decision.size` to `MAX_POSITION`
   - Ensures single position isn't too large

   **Notional Value Check**:
   - Calculates `size * price`
   - Compares to `MAX_NOTIONAL_PER_TRADE`
   - Prevents oversized dollar exposure

   **Daily Loss Check**:
   - Checks accumulated losses today
   - Compares to `MAX_DAILY_LOSS`
   - Stops trading if limit exceeded

8. **Order Execution**:
   - **Dry-Run Mode**: Logs simulated trade
   - **Live Mode**: Calls `PolymarketClient.submit_order()`
     - Constructs order parameters
     - Signs transaction with private key
     - Submits to CLOB
     - Waits for confirmation
     - Returns `OrderResult`

9. **Post-Execution**:
   - Logs result (status, message)
   - Updates trade timestamp queue
   - Updates loss accumulator
   - Logs metrics

#### e) Safety Monitoring

Continuous throughout execution:

- **Signal Handling**: Catches Ctrl+C, SIGTERM for graceful shutdown
- **Exception Handling**: Catches and logs all errors, continues running
- **Kill Switch**: Checked every cycle before trading
- **Loss Accumulation**: Tracks and enforces daily loss limits

---

## 8. AI Decision Engine Deep Dive

### How the LLM is Prompted

The agent constructs a structured prompt with:

1. **System Context**: Defines LLM's role as trading advisor
2. **Market Data**: Current state of the market
3. **Output Format**: JSON schema for decisions
4. **Risk Guidelines**: Emphasizes conservative trading

### Prompt Template

```python
def _build_prompt(self, market_data: Dict[str, Any]) -> str:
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
```

### Example Prompt (With Real Data)

```
You are a trading advisor analyzing market data. Based on the following information, provide a trading decision:

Market Data:
{
  "market_id": "21742633143463906290569050155826241533067272736897614950488156847949938836455",
  "last_price": 0.52,
  "bid": 0.51,
  "ask": 0.53,
  "volume_24h": 125000.0,
  "description": "Will Bitcoin be above $100k on Dec 31, 2024?"
}

Respond with a JSON object containing:
- action: "buy", "sell", or "hold"
- size: the quantity to trade (float, 0 for hold)
- price: target price (float or null for market order)
- confidence: confidence level from 0.0 to 1.0
- reasoning: brief explanation of your decision

Remember to consider risk management and only trade when you have sufficient confidence.
```

### Example LLM Responses

**Bullish Decision**:
```json
{
  "action": "buy",
  "size": 1.0,
  "price": 0.52,
  "confidence": 0.70,
  "reasoning": "Recent Bitcoin price momentum suggests increased probability of reaching $100k. Current market price of 0.52 appears undervalued given trend. Moderate confidence due to volatility."
}
```

**Bearish Decision**:
```json
{
  "action": "sell",
  "size": 0.5,
  "price": 0.51,
  "confidence": 0.65,
  "reasoning": "Market appears to be overestimating probability. Recent regulatory news creates headwinds. Selling half position to reduce exposure."
}
```

**Hold Decision**:
```json
{
  "action": "hold",
  "size": 0.0,
  "price": null,
  "confidence": 0.85,
  "reasoning": "Insufficient information to make confident decision. Current price reflects fair value. Waiting for more data."
}
```

### Response Parsing Logic

The agent parses LLM responses robustly:

```python
def _parse_decision(self, content: str) -> TradingDecision:
    # Extract JSON (even if embedded in text)
    json_match = re.search(r"\{.*\}", content, re.DOTALL)
    
    if json_match:
        data = json.loads(json_match.group())
    else:
        data = json.loads(content)
    
    # Normalize action to enum
    action_str = data.get("action", "hold").lower()
    action = Action(action_str)  # BUY, SELL, or HOLD
    
    # Build structured decision
    return TradingDecision(
        action=action,
        size=float(data.get("size", 0.0)),
        price=data.get("price"),  # Can be None for market orders
        confidence=float(data.get("confidence", 0.0)),
        reasoning=data.get("reasoning")
    )
```

### Confidence Scoring Methodology

The LLM provides confidence scores (0.0 to 1.0):

- **0.0-0.3**: Very uncertain, likely results in HOLD
- **0.3-0.5**: Low confidence, small position sizes
- **0.5-0.7**: Moderate confidence, standard position sizes
- **0.7-0.9**: High confidence, larger positions (within limits)
- **0.9-1.0**: Very high confidence (rare, treat with skepticism)

**Future Enhancement**: Confidence could scale position size:
```python
adjusted_size = base_size * confidence * confidence_multiplier
```

### Decision-Making Frequency

- **Default**: Every 60 seconds (`LOOP_INTERVAL=60`)
- **Cost Impact**: At 60s interval, ~1440 decisions/day
  - With `gpt-4o-mini`: ~$14.40/day
  - With `gpt-4`: ~$43.20/day
  - With `claude-3-sonnet`: ~$21.60/day
- **Rate Limiting**: `MAX_TRADES_PER_HOUR` caps actual trades

**Optimization**: Increase `LOOP_INTERVAL` for slower, cheaper operation:
- `LOOP_INTERVAL=300` (5 min): ~$3-9/day

### Mock Decision Logic

When no LLM is available, simple heuristics apply:

```python
def _get_mock_decision(self, market_data: Dict[str, Any]) -> TradingDecision:
    current_price = market_data.get("last_price", 0.5)
    
    if current_price < 0.45:
        # Extreme underpricing
        return TradingDecision(
            action=Action.BUY,
            size=0.1,
            price=None,
            confidence=0.6,
            reasoning="Mock: Price below 0.45, buying signal"
        )
    elif current_price > 0.55:
        # Extreme overpricing
        return TradingDecision(
            action=Action.SELL,
            size=0.1,
            price=None,
            confidence=0.6,
            reasoning="Mock: Price above 0.55, selling signal"
        )
    else:
        # Neutral
        return TradingDecision(
            action=Action.HOLD,
            size=0.0,
            price=None,
            confidence=0.8,
            reasoning="Mock: Price in neutral range, holding"
        )
```

---

## 9. Trading Logic Details

### Order Types Used

#### Market Orders
- **When**: `decision.price == None`
- **Execution**: Immediate at best available price
- **Pros**: Guaranteed execution
- **Cons**: Slippage, less control

#### Limit Orders
- **When**: `decision.price` is specified
- **Execution**: Only at specified price or better
- **Pros**: Price control, potentially better fills
- **Cons**: May not execute, requires monitoring

**Current Implementation**: Supports both, chosen by LLM.

### Position Sizing Algorithm

Currently simple, can be enhanced:

**Basic Approach**:
```python
size = min(decision.size, settings.max_position)
```

**Future Enhancement - Confidence-Based**:
```python
base_size = 1.0
risk_factor = 0.5  # Conservative multiplier
size = base_size * decision.confidence * risk_factor
size = min(size, settings.max_position)
```

**Future Enhancement - Kelly Criterion**:
```python
# Kelly fraction: f = (bp - q) / b
# b = odds, p = probability, q = 1-p
def kelly_size(confidence: float, price: float) -> float:
    p = confidence
    q = 1 - confidence
    b = (1 / price) - 1  # Implied odds
    kelly_fraction = (b * p - q) / b
    # Use fractional Kelly (e.g., 0.25x) for safety
    return max_position * kelly_fraction * 0.25
```

### Entry and Exit Strategies

**Current Entry Strategy**:
- LLM decides when to enter
- No automated entry signals
- Respects risk limits

**Current Exit Strategy**:
- LLM decides when to exit
- No automated stop-loss
- No take-profit targets

**Future Enhancements**:
- **Stop-Loss**: Automatic exit at X% loss
- **Take-Profit**: Automatic exit at X% gain
- **Time-Based**: Exit before market resolution
- **Portfolio Management**: Coordinated position sizing across markets

### Managing Multiple Positions

**Current Limitation**: Agent trades one market at a time.

**To Trade Multiple Markets**:
1. Run multiple agent instances with different `MARKET_ID`
2. Use separate wallets or coordinate to avoid conflicts
3. Aggregate risk limits manually

**Future Enhancement**: Multi-market portfolio manager:
```python
# Conceptual future feature
markets = ["market_1", "market_2", "market_3"]
portfolio_manager = PortfolioManager(
    markets=markets,
    total_capital=10000,
    max_positions=5
)
```

---

## 10. Safety Mechanisms

### Maximum Position Size Limit

**Configuration**: `MAX_POSITION=1.0`

**Enforcement**:
```python
def _within_size_limit(self, decision: TradingDecision) -> bool:
    return decision.size <= self._settings.max_position
```

**Purpose**: Prevents any single position from being too large.

**Recommendation**: Set to 5-10% of total capital.

### Maximum Notional Per Trade

**Configuration**: `MAX_NOTIONAL_PER_TRADE=100.0`

**Enforcement**:
```python
def _within_notional_limit(self, decision: TradingDecision, market_snapshot: dict) -> bool:
    reference_price = decision.price or market_snapshot.get("last_price")
    notional = abs(decision.size * reference_price)
    return notional <= self._settings.max_notional_per_trade
```

**Purpose**: Limits dollar value at risk per trade.

### Daily Loss Limit

**Configuration**: `MAX_DAILY_LOSS=500.0`

**Enforcement**:
```python
def _within_loss_limit(self) -> bool:
    return abs(self._loss_accumulator) < self._settings.max_daily_loss
```

**Current Limitation**: Loss tracking is a proxy (not actual PnL).

**Enhancement Needed**: Track realized PnL from closed positions.

### Trade Rate Limiting

**Configuration**: `MAX_TRADES_PER_HOUR=10`

**Enforcement**:
```python
def _within_rate_limit(self) -> bool:
    now = time.time()
    window = 3600  # one hour
    
    # Remove trades older than 1 hour
    while self._trade_timestamps and now - self._trade_timestamps[0] > window:
        self._trade_timestamps.popleft()
    
    return len(self._trade_timestamps) < self._settings.max_trades_per_hour
```

**Purpose**: Prevents rapid-fire trading that could indicate malfunction.

### Kill Switch Implementation

**Two Methods**:

#### 1. Environment Variable
```bash
TRADING_KILL_SWITCH=1  # Activates kill switch
```

Requires restarting agent to deactivate.

#### 2. File-Based (Recommended)
```bash
KILL_SWITCH_FILE=/home/user/killswitch.txt
```

**Activate**:
```bash
echo "1" > killswitch.txt
```

**Deactivate**:
```bash
echo "0" > killswitch.txt
```

No restart needed!

**Implementation**:
```python
def create_kill_switch(settings: Settings) -> Callable[[], bool]:
    def kill_switch_check() -> bool:
        if settings.trading_kill_switch:
            return True
        
        if settings.kill_switch_file:
            path = Path(settings.kill_switch_file)
            if path.exists():
                content = path.read_text().strip().lower()
                if content in {"1", "true", "on", "halt", "stop"}:
                    return True
        
        return False
    
    return kill_switch_check
```

### Error Handling and Recovery

**Main Loop Error Handling**:
```python
try:
    context = trader.run_cycle()
except KeyboardInterrupt:
    logger.info("Keyboard interrupt detected. Shutting down...")
    break
except Exception as exc:
    logger.error("Error in trading cycle: %s", exc, exc_info=True)
    # Continue to next cycle
```

**API Error Handling**:
- Connection failures: Retry with exponential backoff (future)
- Invalid responses: Fall back to HOLD decision
- Authentication errors: Log and skip cycle

**Graceful Shutdown**:
```python
def _signal_handler(self, sig, _) -> None:
    logger.info("Received signal %s. Initiating graceful shutdown...", sig)
    self.running = False
```

Ensures agent stops cleanly on Ctrl+C or system signals.

---

## 11. Running the Agent

### Basic Execution

**Start the agent**:
```bash
python main.py
```

**Expected output**:
```
2024-01-15 10:30:00 - __main__ - INFO - Starting trading agent with market_id=example-market-id
2024-01-15 10:30:00 - __main__ - INFO - Dry-run mode: True
2024-01-15 10:30:00 - trading_agent.ai_agent - INFO - Initialized AI agent with provider: openai
2024-01-15 10:30:00 - trading_agent.polymarket_client - INFO - Polymarket client initialized
2024-01-15 10:30:00 - __main__ - INFO - === Trading cycle 1 ===
2024-01-15 10:30:01 - trading_agent.ai_agent - INFO - Decision: action=hold size=0.0 price=None confidence=0.80
2024-01-15 10:30:01 - trading_agent.trader - INFO - Hold decision received; no trade executed.
2024-01-15 10:30:01 - __main__ - INFO - Sleeping for 60 seconds...
```

**Stop the agent**:
- Press `Ctrl+C` for graceful shutdown
- Or use kill switch

### Running in Background (Linux/macOS)

#### Option 1: Screen

**Install screen**:
```bash
sudo apt install screen  # Ubuntu/Debian
brew install screen      # macOS
```

**Start in screen session**:
```bash
screen -S trading-agent
python main.py
# Press Ctrl+A then D to detach
```

**Reattach**:
```bash
screen -r trading-agent
```

**Kill session**:
```bash
screen -X -S trading-agent quit
```

#### Option 2: tmux

**Install tmux**:
```bash
sudo apt install tmux  # Ubuntu/Debian
brew install tmux      # macOS
```

**Start in tmux session**:
```bash
tmux new -s trading-agent
python main.py
# Press Ctrl+B then D to detach
```

**Reattach**:
```bash
tmux attach -t trading-agent
```

**Kill session**:
```bash
tmux kill-session -t trading-agent
```

#### Option 3: nohup

**Run with nohup**:
```bash
nohup python main.py > agent_output.log 2>&1 &
```

**Check if running**:
```bash
ps aux | grep main.py
```

**Stop**:
```bash
kill <PID>
```

### Running as Systemd Service (Linux)

**Create service file** `/etc/systemd/system/trading-agent.service`:

```ini
[Unit]
Description=Polymarket Trading Agent
After=network.target

[Service]
Type=simple
User=youruser
WorkingDirectory=/home/youruser/polymarket-trading-agent
Environment="PATH=/home/youruser/polymarket-trading-agent/.venv/bin"
ExecStart=/home/youruser/polymarket-trading-agent/.venv/bin/python main.py
Restart=on-failure
RestartSec=10

[Install]
WantedBy=multi-user.target
```

**Enable and start**:
```bash
sudo systemctl daemon-reload
sudo systemctl enable trading-agent
sudo systemctl start trading-agent
```

**Check status**:
```bash
sudo systemctl status trading-agent
```

**View logs**:
```bash
sudo journalctl -u trading-agent -f
```

**Stop**:
```bash
sudo systemctl stop trading-agent
```

### Switching from Dry-Run to Live Trading

**After thorough testing**:

1. **Verify funds**: Ensure wallet has sufficient USDC
2. **Set realistic limits**: Adjust `MAX_DAILY_LOSS`, etc.
3. **Monitor closely**: Watch first few live trades
4. **Edit `.env`**:
   ```bash
   DRY_RUN=false
   ```
5. **Restart agent**:
   ```bash
   # Stop current instance
   # Ctrl+C or kill process
   
   # Start with live trading
   python main.py
   ```

**Verification**:
- Log should show: `Dry-run mode: False`
- Trades should appear on Polymarket platform
- Wallet balance should change

---

## 12. Monitoring & Logs

### Log File Location

**Default**: `trading_agent.log` in the same directory as `main.py`

**Custom location**:
```bash
LOG_FILE=/var/log/trading-agent/agent.log
```

### Log Format

```
TIMESTAMP - MODULE - LEVEL - MESSAGE
```

**Example**:
```
2024-01-15 10:30:00,123 - trading_agent.trader - INFO - Decision for market example: action=buy size=1.0 price=0.45 confidence=0.70
2024-01-15 10:30:01,456 - trading_agent.polymarket_client - INFO - Submitting order: market_id=example outcome= side=buy size=1.0 price=0.45
2024-01-15 10:30:02,789 - trading_agent.trader - INFO - Execution result: status=FILLED message=...
```

### What Gets Logged

**INFO Level** (default):
- Agent startup and configuration
- Each trading cycle start
- Market data fetch
- AI decisions (action, size, price, confidence)
- Trade executions and results
- Safety check failures
- Kill switch activations
- Shutdown events

**DEBUG Level**:
- Detailed market data
- Full LLM prompts and responses
- API request/response details
- Internal state changes

**WARNING Level**:
- Missing configuration
- API connection issues
- Rate limit warnings
- Position size violations

**ERROR Level**:
- API failures
- Decision parsing errors
- Trade execution failures
- Fatal configuration errors

### Monitoring Agent Performance

#### Real-Time Log Monitoring

**Follow logs**:
```bash
tail -f trading_agent.log
```

**Filter for trades**:
```bash
grep "Execution result" trading_agent.log
```

**Filter for errors**:
```bash
grep "ERROR" trading_agent.log
```

#### Key Metrics to Track

**Trading Activity**:
- Number of trades per hour/day
- Buy vs Sell ratio
- Average position size
- Trade execution success rate

**Performance Metrics**:
- Realized profit/loss
- Win rate
- Average hold time
- Sharpe ratio (advanced)

**Safety Metrics**:
- Times rate limited
- Times position limit hit
- Daily loss remaining
- Kill switch activations

#### Log Analysis Script

Create `analyze_logs.py`:

```python
import re
from collections import Counter
from datetime import datetime

log_file = "trading_agent.log"

trades = []
decisions = {"buy": 0, "sell": 0, "hold": 0}
errors = 0

with open(log_file, "r") as f:
    for line in f:
        if "Decision for market" in line:
            if "action=buy" in line:
                decisions["buy"] += 1
            elif "action=sell" in line:
                decisions["sell"] += 1
            elif "action=hold" in line:
                decisions["hold"] += 1
        
        if "Execution result: status=FILLED" in line:
            trades.append(line)
        
        if " ERROR " in line:
            errors += 1

print(f"Total Decisions: {sum(decisions.values())}")
print(f"  Buy: {decisions['buy']}")
print(f"  Sell: {decisions['sell']}")
print(f"  Hold: {decisions['hold']}")
print(f"\nTotal Trades Executed: {len(trades)}")
print(f"Total Errors: {errors}")
```

Run: `python analyze_logs.py`

### Alert Setup Recommendations

**Option 1: Email Alerts on Errors**

Install `sendmail` or use SMTP library:

```python
import smtplib
from email.message import EmailMessage

def send_alert(subject, body):
    msg = EmailMessage()
    msg.set_content(body)
    msg["Subject"] = subject
    msg["From"] = "trading-agent@yourdomain.com"
    msg["To"] = "you@example.com"
    
    with smtplib.SMTP("smtp.gmail.com", 587) as server:
        server.starttls()
        server.login("your_email", "your_password")
        server.send_message(msg)
```

**Option 2: Webhook Alerts**

Use services like Slack, Discord, or Telegram:

```python
import requests

def send_slack_alert(message):
    webhook_url = "https://hooks.slack.com/services/YOUR/WEBHOOK/URL"
    payload = {"text": message}
    requests.post(webhook_url, json=payload)
```

**Option 3: PagerDuty/Opsgenie**

For production monitoring.

### Rotating Logs

To prevent log files from growing indefinitely:

**Using Python's RotatingFileHandler** (modify `config.py`):

```python
from logging.handlers import RotatingFileHandler

handler = RotatingFileHandler(
    settings.log_file,
    maxBytes=10*1024*1024,  # 10MB
    backupCount=5  # Keep 5 old files
)
```

**Using logrotate (Linux)**:

Create `/etc/logrotate.d/trading-agent`:

```
/path/to/trading_agent.log {
    daily
    rotate 7
    compress
    delaycompress
    missingok
    notifempty
}
```

---

## 13. Testing & Validation

### Start With Small Amounts

**Testing Progression**:

1. **Mock Mode** (No API keys):
   - Test agent execution flow
   - Validate configuration
   - Ensure no crashes
   - Duration: 1-2 hours

2. **Dry-Run Mode with Real LLM**:
   - Test LLM integration
   - Validate decision quality
   - Check decision frequency
   - Duration: 24-48 hours

3. **Live Trading - Minimal Capital** ($10-20):
   - Test actual trade execution
   - Verify Polymarket integration
   - Check fee calculations
   - Duration: 1-2 days

4. **Live Trading - Small Capital** ($50-100):
   - Test with realistic amounts
   - Monitor performance
   - Validate risk limits
   - Duration: 1-2 weeks

5. **Live Trading - Full Capital**:
   - Deploy with confidence
   - Continue monitoring closely

### Testing Without Risking Funds

**Option 1: Dry-Run Mode**

```bash
DRY_RUN=true
```

- All decisions logged
- No actual trades executed
- Test decision-making logic
- Validate LLM integration

**Option 2: Mock LLM**

```bash
LLM_PROVIDER=mock
```

- Uses simple heuristics
- No API costs
- Tests infrastructure

**Option 3: Testnet (If Available)**

Polymarket doesn't have a public testnet, but you can:
- Use a separate wallet with minimal funds
- Trade small, low-cost markets
- Test in low-liquidity markets (careful!)

### Validation Checklist Before Going Live

- [ ] **Configuration**
  - [ ] All environment variables set correctly
  - [ ] Wallet private key valid
  - [ ] LLM API key valid
  - [ ] Market ID correct
  - [ ] Risk limits appropriate

- [ ] **Wallet & Funding**
  - [ ] Wallet funded with USDC on Polygon
  - [ ] Balance checked on PolygonScan
  - [ ] Private key backed up securely
  - [ ] Test withdrawal successful

- [ ] **Testing**
  - [ ] Agent runs without crashes in dry-run mode
  - [ ] LLM making reasonable decisions
  - [ ] Logs being written correctly
  - [ ] Kill switch works
  - [ ] Error handling works

- [ ] **Safety**
  - [ ] `MAX_DAILY_LOSS` set appropriately
  - [ ] `MAX_NOTIONAL_PER_TRADE` reasonable
  - [ ] `MAX_TRADES_PER_HOUR` prevents spam
  - [ ] Kill switch configured

- [ ] **Monitoring**
  - [ ] Can access and read logs
  - [ ] Alerts configured (optional)
  - [ ] Know how to check wallet balance
  - [ ] Know how to stop agent

### Common Issues During Testing

**Issue**: Agent starts but doesn't make decisions
- **Cause**: LLM API key invalid
- **Solution**: Check API key, verify account has credits

**Issue**: "SIMULATED" trades even with `DRY_RUN=false`
- **Cause**: `POLYMARKET_PRIVATE_KEY` missing or invalid
- **Solution**: Verify private key in `.env`

**Issue**: Decisions always "hold"
- **Cause**: Low confidence, insufficient market data
- **Solution**: Choose more liquid markets, adjust prompts

**Issue**: Rate limited quickly
- **Cause**: `MAX_TRADES_PER_HOUR` too low
- **Solution**: Increase limit or decrease decision aggressiveness

**Issue**: High LLM costs
- **Cause**: Short `LOOP_INTERVAL`, expensive model
- **Solution**: Increase interval, use cheaper model (`gpt-4o-mini`)

---

## 14. Troubleshooting

### Connection Errors

**Symptom**: `Failed to fetch market data` or `Connection refused`

**Possible Causes**:
1. **No internet connection**
   - Test: `ping polymarket.com`
   - Solution: Check network

2. **Polymarket API down**
   - Test: Visit [polymarket.com](https://polymarket.com)
   - Solution: Wait for service restoration

3. **Firewall blocking connection**
   - Test: `curl https://clob.polymarket.com`
   - Solution: Allow outbound HTTPS

4. **Incorrect `POLYMARKET_HOST`**
   - Check: Verify `.env` has `POLYMARKET_HOST=https://clob.polymarket.com`

### Authentication Failures

**Symptom**: `Authentication failed` or `Invalid signature`

**Possible Causes**:
1. **Invalid private key format**
   - Check: Private key should start with `0x` and be 66 characters
   - Solution: Re-export from wallet

2. **Wrong network/chain ID**
   - Check: `POLYMARKET_CHAIN_ID=137` (Polygon mainnet)
   - Solution: Verify chain ID

3. **Private key mismatch**
   - Check: Derive address and verify it matches funded wallet
   - Solution: Use correct private key

**Debug Script**:
```python
from eth_account import Account

private_key = "0x..."  # From .env
try:
    account = Account.from_key(private_key)
    print(f"✓ Valid private key")
    print(f"  Address: {account.address}")
except Exception as e:
    print(f"✗ Invalid private key: {e}")
```

### Trade Execution Failures

**Symptom**: `Failed to submit order` or `Order rejected`

**Possible Causes**:
1. **Insufficient balance**
   - Check: View balance on PolygonScan
   - Solution: Add USDC to wallet

2. **Insufficient gas (MATIC)**
   - Check: Wallet needs small amount of MATIC for gas
   - Solution: Send ~0.1 MATIC to wallet

3. **Invalid order parameters**
   - Check: Logs show price, size, market_id
   - Solution: Verify market_id, adjust limits

4. **Market closed/resolved**
   - Check: Market status on Polymarket
   - Solution: Choose active market

5. **Price out of bounds**
   - Check: Prices must be between 0.01 and 0.99
   - Solution: Validate decision price

### Low Balance Warnings

**Symptom**: Trading stops, log shows balance warning

**Solution**:
1. Check balance: `https://polygonscan.com/address/<your-address>`
2. Send more USDC to wallet
3. Restart agent (balance checked on startup)

**Future Enhancement**: Automatic balance monitoring and alerts.

### API Rate Limits

**Polymarket Rate Limits**:
- Usually generous for retail users
- Monitor response headers for limit info

**Symptom**: `429 Too Many Requests`

**Solutions**:
1. Increase `LOOP_INTERVAL` (reduce request frequency)
2. Implement exponential backoff (future feature)
3. Contact Polymarket support for higher limits

**LLM Rate Limits**:

**OpenAI**:
- Free tier: Very limited
- Paid tier: Usually sufficient
- Error: `RateLimitError`

**Anthropic**:
- Similar to OpenAI
- Check usage at console.anthropic.com

**Solution**: Upgrade to paid tier or implement request queuing.

### Common Error Messages

**Error**: `ModuleNotFoundError: No module named 'py_clob_client'`
- **Cause**: Dependencies not installed
- **Solution**: `pip install -r requirements.txt`

**Error**: `FileNotFoundError: [Errno 2] No such file or directory: '.env'`
- **Cause**: `.env` file missing
- **Solution**: `cp .env.example .env` and edit

**Error**: `ValueError: Action must be 'buy', 'sell', or 'hold'`
- **Cause**: LLM returned invalid action
- **Solution**: Check LLM prompt, validate model version

**Error**: `Kill switch activated`
- **Cause**: Kill switch triggered
- **Solution**: Check `TRADING_KILL_SWITCH` and `KILL_SWITCH_FILE`

**Error**: `Daily loss threshold reached`
- **Cause**: `MAX_DAILY_LOSS` exceeded
- **Solution**: Review trades, reset loss counter (restart agent), or increase limit

### Debugging Tips

**Enable Debug Logging**:
```bash
LOG_LEVEL=DEBUG
```

**Test LLM Connection Separately**:
```python
import openai

client = openai.OpenAI(api_key="sk-...")
response = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[{"role": "user", "content": "Hello"}]
)
print(response)
```

**Test Polymarket Connection**:
```python
from py_clob_client.client import ClobClient

client = ClobClient(
    host="https://clob.polymarket.com",
    key="0x...",
    chain_id=137
)

# Should not raise error
print("✓ Connection successful")
```

**Check Market Validity**:
```python
market_id = "your-market-id"
response = client.get_market(market_id)
print(response)
```

---

## 15. Security Best Practices

### Private Key Storage and Protection

**DO**:
- ✅ Store private key in `.env` file (not committed to git)
- ✅ Use dedicated wallet for agent (not personal funds)
- ✅ Set restrictive file permissions: `chmod 600 .env`
- ✅ Backup private key to secure, offline location
- ✅ Use hardware wallet for long-term storage of main funds

**DON'T**:
- ❌ Commit `.env` to version control
- ❌ Share private key via email, chat, or unsecured channels
- ❌ Store private key in plain text on cloud services
- ❌ Use same wallet for multiple purposes
- ❌ Store large amounts in hot wallet (agent wallet)

### API Key Security

**DO**:
- ✅ Rotate API keys periodically
- ✅ Use separate API keys for development vs production
- ✅ Monitor API usage for anomalies
- ✅ Revoke unused keys immediately

**DON'T**:
- ❌ Hardcode API keys in source code
- ❌ Share API keys publicly (GitHub, forums, etc.)
- ❌ Use personal API keys on shared servers

### Running on Secure Servers

**Best Practices**:
1. **Use SSH key authentication** (not passwords)
2. **Enable firewall** (`ufw`, `iptables`)
3. **Keep system updated**: `sudo apt update && sudo apt upgrade`
4. **Use non-root user** for agent
5. **Enable automatic security updates**
6. **Monitor system logs**: `/var/log/auth.log`
7. **Use VPN** when accessing remotely

**Server Recommendations**:
- **DigitalOcean**, **Linode**, **AWS EC2**: Good options
- **Avoid shared hosting**: Need full control
- **Minimum specs**: 1 CPU, 2GB RAM, 20GB disk

**Server Hardening Checklist**:
- [ ] SSH configured with key-only auth
- [ ] Firewall enabled (allow SSH, block everything else)
- [ ] Fail2ban installed (prevents brute force)
- [ ] Automatic security updates enabled
- [ ] Regular backups configured
- [ ] Monitoring/alerting set up

### Backup Strategies

**What to Backup**:
1. **Private key** (most critical!)
2. `.env` file (encrypted)
3. Configuration files
4. Log files (for analysis)
5. Custom strategy code

**Backup Methods**:

**Offline Backup (Recommended for Private Key)**:
```bash
# Print private key and store physically
echo $POLYMARKET_PRIVATE_KEY

# Or save to USB drive
cp .env /media/usb/env_backup_$(date +%Y%m%d)

# Encrypt before storing
gpg -c .env  # Creates .env.gpg
```

**Automated Backups**:
```bash
#!/bin/bash
# backup_agent.sh

BACKUP_DIR="/backup/trading-agent"
DATE=$(date +%Y%m%d_%H%M%S)

# Create backup directory
mkdir -p $BACKUP_DIR

# Backup logs
cp trading_agent.log $BACKUP_DIR/log_$DATE.txt

# Backup config (encrypted)
gpg -c .env -o $BACKUP_DIR/env_$DATE.gpg

# Remove old backups (keep 30 days)
find $BACKUP_DIR -name "*.gpg" -mtime +30 -delete
```

**Run daily**:
```bash
crontab -e
# Add line:
0 2 * * * /path/to/backup_agent.sh
```

### Access Control

**Limit File Permissions**:
```bash
chmod 600 .env              # Only owner can read/write
chmod 700 .                 # Only owner can access directory
chmod 600 trading_agent.log # Only owner can read logs
```

**Separate User**:
```bash
# Create dedicated user
sudo useradd -m -s /bin/bash tradingagent

# Run agent as this user
sudo -u tradingagent python main.py
```

**Multi-Factor Authentication**:
- Enable MFA on server access (SSH keys + authenticator)
- Enable MFA on LLM provider accounts
- Enable MFA on Polymarket account

### Monitoring for Security Issues

**Watch for**:
- Unexpected trades (check logs regularly)
- Unusual API usage (LLM provider dashboards)
- Unauthorized SSH attempts (`/var/log/auth.log`)
- Balance changes (monitor wallet on PolygonScan)

**Set up alerts**:
```python
# Alert on unexpected balance change
current_balance = get_balance()
if abs(current_balance - expected_balance) > threshold:
    send_alert("Unexpected balance change!")
```

### Incident Response Plan

**If private key compromised**:
1. **Immediately**: Transfer all funds out of wallet
2. Generate new wallet
3. Update `.env` with new private key
4. Investigate how compromise occurred
5. Review all recent transactions

**If API key compromised**:
1. Revoke API key immediately
2. Generate new API key
3. Update `.env`
4. Review API usage logs

**If unauthorized trades detected**:
1. Activate kill switch immediately
2. Stop agent
3. Review logs to identify cause
4. Check for system compromise
5. Consider withdrawing funds

---

## 16. FAQ

### How much money should I start with?

**Recommendation**:
- **Testing**: $50-100 to test functionality
- **Learning**: $200-500 to understand market dynamics
- **Active trading**: $1,000-5,000 for meaningful returns

**Important**: Only invest what you can afford to lose completely.

### What markets should I trade?

**Good Markets**:
- High liquidity (>$100k total volume)
- Clear resolution criteria
- Reasonable timeframe (not too short, not too long)
- Topics with available information for LLM

**Example Good Markets**:
- Major election outcomes
- Economic indicators (unemployment rate, GDP)
- Cryptocurrency price predictions
- Major sports championships

**Avoid**:
- Very low liquidity markets
- Ambiguous resolution criteria
- Markets resolving in minutes/hours (too fast)
- Obscure topics with limited information

**Finding Markets**:
Visit [polymarket.com](https://polymarket.com), browse categories, and copy market ID from URL.

### How often does the agent trade?

**Decision Frequency**: Every `LOOP_INTERVAL` seconds (default 60)

**Actual Trade Frequency**: Depends on:
- LLM decisions (how often it chooses to trade)
- Risk limits (`MAX_TRADES_PER_HOUR`)
- Market conditions

**Typical Behavior**:
- Most cycles result in "hold" decision
- Active trading: 5-20 trades per day
- Conservative: 1-5 trades per day

### Can I run multiple agents?

**Yes, but carefully**:

**Option 1: Multiple Markets**
```bash
# Agent 1
MARKET_ID=market_1

# Agent 2 (separate directory/config)
MARKET_ID=market_2
```

Use different wallets or coordinate risk limits.

**Option 2: Same Market, Different Strategies**
- Different LLM providers (OpenAI vs Anthropic)
- Different prompts
- Different risk parameters

**Caution**: Avoid conflicts, ensure total capital allocated appropriately.

### What are the risks?

**Financial Risks**:
- **Loss of capital**: Markets can move against you
- **Fees**: Trading fees reduce profits
- **Gas costs**: Transaction fees (small on Polygon)
- **Slippage**: Execution price may differ from expected

**Technical Risks**:
- **Bugs**: Software errors could cause losses
- **API failures**: Connectivity issues
- **Key compromise**: Security breaches

**Market Risks**:
- **Volatility**: Sudden price swings
- **Liquidity**: Difficulty exiting positions
- **Market manipulation**: Price manipulation by other traders

**AI Risks**:
- **Bad decisions**: LLM may make irrational choices
- **Overfitting**: Strategy works in testing, fails live
- **Black swan events**: Unexpected market conditions

### How do I stop the agent?

**Method 1: Keyboard Interrupt**
```bash
# Press Ctrl+C in terminal
```

**Method 2: Kill Switch (File)**
```bash
echo "1" > killswitch.txt
```

**Method 3: Kill Process**
```bash
ps aux | grep main.py
kill <PID>
```

**Method 4: Systemd** (if running as service)
```bash
sudo systemctl stop trading-agent
```

**Graceful vs Forced**:
- Ctrl+C and kill switch are graceful (agent finishes current cycle)
- `kill -9 <PID>` is forced (immediate, not recommended)

### Can I customize the strategy?

**Yes, multiple ways**:

**1. Modify Prompts** (`trading_agent/ai_agent.py`):
```python
def _build_prompt(self, market_data: Dict[str, Any]) -> str:
    # Add your custom instructions
    return f"""
You are an expert trader specializing in political markets.
Use the following strategy:
- Only trade when confidence > 0.7
- Prefer limit orders over market orders
- Focus on arbitrage opportunities

Market Data:
{market_data}

...
"""
```

**2. Implement Custom Decision Logic**:
Replace `_get_mock_decision()` with your own algorithm:
```python
def _get_custom_decision(self, market_data: Dict[str, Any]) -> TradingDecision:
    # Your custom trading logic
    pass
```

**3. Adjust Risk Parameters**:
Modify `.env` limits to match your risk tolerance.

**4. Add Technical Indicators**:
Integrate external data sources, calculate indicators.

**5. Multi-Factor Analysis**:
Combine multiple data sources (news, sentiment, technical analysis).

### What if the LLM makes bad decisions?

**Short-term**:
- Activate kill switch
- Review recent decisions in logs
- Adjust prompts or risk limits

**Medium-term**:
- Change to different LLM provider
- Implement additional validation logic
- Add manual approval for large trades

**Long-term**:
- Develop custom decision logic
- Implement machine learning model
- Add performance-based weighting

**Remember**: The LLM is a tool, not infallible. Always monitor and validate.

### How do I measure performance?

**Key Metrics**:

**1. Return on Investment (ROI)**:
```
ROI = (Ending Balance - Starting Balance) / Starting Balance * 100%
```

**2. Win Rate**:
```
Win Rate = Winning Trades / Total Trades * 100%
```

**3. Profit Factor**:
```
Profit Factor = Gross Profit / Gross Loss
```

**4. Sharpe Ratio** (risk-adjusted return):
```
Sharpe = (Mean Return - Risk-Free Rate) / Std Dev of Returns
```

**5. Maximum Drawdown**:
Maximum peak-to-trough decline.

**Tracking Performance**:
```python
# Add to trader.py
class PerformanceTracker:
    def __init__(self):
        self.trades = []
        self.starting_balance = 0
    
    def record_trade(self, trade):
        self.trades.append(trade)
    
    def calculate_roi(self):
        current_balance = get_balance()
        return (current_balance - self.starting_balance) / self.starting_balance
```

---

## 17. Limitations & Disclaimers

### Experimental Nature

⚠️ **CRITICAL DISCLAIMER**:

This software is **experimental** and provided **as-is** with no warranties of any kind. Key limitations:

1. **No Financial Advice**: This is not financial, investment, or trading advice
2. **No Guarantees**: Past performance does not indicate future results
3. **Alpha Software**: May contain bugs, errors, or unexpected behaviors
4. **Limited Testing**: Has not been extensively tested in all market conditions
5. **No Support**: No guarantee of support, updates, or bug fixes

### Trading Risks and Potential Losses

**You can lose money. Potentially all of it.**

- **Market Risk**: Prediction markets are inherently uncertain
- **Volatility**: Prices can change rapidly
- **Liquidity Risk**: May not be able to exit positions
- **Counterparty Risk**: Exchange or market risks
- **Systematic Risk**: Overall market crashes
- **Model Risk**: AI decisions may be consistently wrong

**Historical Note**: Many algorithmic trading systems have failed spectacularly, causing significant losses.

### No Guarantee of Profits

**Reality Check**:
- Most traders lose money
- Prediction markets are competitive
- Edge is difficult to maintain
- Fees erode profits
- Market efficiency limits opportunities

**This agent**:
- Has no proven track record
- May underperform random trading
- May lose money consistently
- Is not optimized for profit

### Regulatory Considerations

**Important**:
1. **Jurisdiction**: Prediction markets may be restricted or illegal in your jurisdiction
2. **Licensing**: Automated trading may require licenses
3. **Taxation**: Profits may be taxable; consult tax professional
4. **Compliance**: Ensure compliance with local laws
5. **KYC/AML**: Polymarket may have verification requirements

**Disclaimer**: You are responsible for compliance with all applicable laws.

### Use at Your Own Risk

By using this software, you acknowledge:

1. **Full Responsibility**: You accept all risks and responsibility for outcomes
2. **No Liability**: Authors and contributors have no liability for losses
3. **Due Diligence**: You have conducted your own research
4. **Understanding**: You understand how the system works
5. **Risk Tolerance**: You can afford any potential losses

**If you cannot accept these terms, do not use this software.**

### Technical Limitations

**Known Issues**:
- No proper PnL tracking yet
- No portfolio management across multiple markets
- No stop-loss or take-profit automation
- Limited error recovery
- No backtesting framework
- Balance monitoring not implemented
- No position tracking across sessions

**Not Suitable For**:
- Professional trading firms
- Large capital deployment (>$10k)
- High-frequency trading
- Sophisticated strategies requiring low latency
- Users without technical knowledge

### Educational Purpose

This project is intended for:
- **Learning** about algorithmic trading
- **Experimenting** with LLM-based decision making
- **Understanding** prediction markets
- **Prototyping** trading strategies

**Not intended for**:
- Production trading at scale
- Institutional use
- Critical financial operations

---

## 18. Future Enhancements

The following features are planned or suggested for future development:

### Short-Term Enhancements (MVP+)

**1. Balance Monitoring**
- Check wallet balance before each trade
- Alert when balance below threshold
- Auto-stop when balance insufficient

**2. Improved PnL Tracking**
- Track realized profit/loss per trade
- Daily, weekly, monthly reports
- Export to CSV for analysis

**3. Position Tracking**
- Track open positions across sessions
- Display current positions on startup
- Calculate unrealized PnL

**4. Better Market Data**
- Fetch order book depth
- Calculate spread and liquidity metrics
- Include recent trade history in decisions

**5. Enhanced Logging**
- Structured logging (JSON format)
- Trade journal with entry/exit reasoning
- Performance metrics in logs

### Medium-Term Enhancements

**6. Stop-Loss and Take-Profit**
- Automatic exit at loss threshold
- Automatic exit at profit target
- Trailing stop-loss

**7. Multi-Market Support**
- Trade multiple markets simultaneously
- Portfolio risk management
- Correlation analysis

**8. Backtesting Framework**
- Test strategies on historical data
- Performance metrics and visualization
- Optimize parameters

**9. Advanced Risk Management**
- Value at Risk (VaR) calculation
- Position sizing based on Kelly Criterion
- Dynamic risk limits based on volatility

**10. Enhanced AI Features**
- Multi-model ensemble (combine GPT-4 + Claude)
- Confidence calibration and validation
- Learning from past mistakes

### Long-Term Vision

**11. Strategy Marketplace**
- Pluggable strategy modules
- Community-contributed strategies
- Strategy performance leaderboard

**12. Portfolio Dashboard**
- Web interface for monitoring
- Real-time charts and metrics
- Mobile app notifications

**13. Advanced Analytics**
- Machine learning for pattern recognition
- Sentiment analysis from news/social media
- Technical indicator library

**14. Smart Rebalancing**
- Automatic portfolio rebalancing
- Tax-loss harvesting
- Optimal position sizing across markets

**15. Integration with Other Platforms**
- Support for other prediction markets
- DEX integration (Uniswap, etc.)
- Cross-platform arbitrage

**16. Collaborative Features**
- Multi-user risk limits
- Shared strategies
- Copy trading

**17. Advanced Order Types**
- Iceberg orders (split large orders)
- Time-weighted average price (TWAP)
- Conditional orders (if-then)

**18. Improved Security**
- Hardware wallet integration
- Multi-signature support
- Encrypted configuration

### Community Contributions Welcome

Interested in contributing? Areas where help is needed:

- **Testing**: Test in different scenarios, report bugs
- **Documentation**: Improve guides, add examples
- **Features**: Implement enhancements from above list
- **Strategies**: Share successful trading strategies
- **Integrations**: Connect to other services/data sources

See `CONTRIBUTING.md` (if exists) or open an issue/PR on GitHub.

---

## Additional Resources

### Documentation Files

- **SETUP_GUIDE.md**: Detailed step-by-step setup walkthrough
- **TRADING_GUIDE.md**: Comprehensive guide to funding and operating the agent
- **.env.example**: Template with all configuration options

### External Resources

**Polymarket**:
- [Polymarket](https://polymarket.com) - Main platform
- [Polymarket Docs](https://docs.polymarket.com) - Official documentation
- [py-clob-client GitHub](https://github.com/Polymarket/py-clob-client) - Python client library

**LLM Providers**:
- [OpenAI Platform](https://platform.openai.com) - API keys and docs
- [Anthropic Console](https://console.anthropic.com) - API keys and docs

**Blockchain**:
- [Polygon](https://polygon.technology) - Polygon network info
- [PolygonScan](https://polygonscan.com) - Block explorer
- [Polygon Bridge](https://wallet.polygon.technology/bridge) - Bridge assets

**Community**:
- GitHub Issues - Bug reports and feature requests
- Discord/Telegram - Community discussion (if available)

---

## Conclusion

You now have a comprehensive understanding of the Polymarket AI Trading Agent. Remember:

✅ **Start small** - Test thoroughly before deploying significant capital

✅ **Monitor closely** - Review logs and performance regularly

✅ **Manage risk** - Use safety limits and kill switches

✅ **Stay informed** - Keep learning about markets and strategies

✅ **Be responsible** - Accept risks and trade within your means

**Good luck, and trade responsibly!**

---

## License

[Specify license here, e.g., MIT, Apache 2.0, etc.]

## Contact

[Specify contact method for questions/support]

---

**Last Updated**: 2024-01-15
**Version**: 1.0.0
