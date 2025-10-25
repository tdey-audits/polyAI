# Setup Guide - Polymarket AI Trading Agent

This guide walks you through the complete setup process from a fresh system to a running trading agent. Follow each step carefully and in order.

## Table of Contents

1. [Prerequisites Check](#prerequisites-check)
2. [System Preparation](#system-preparation)
3. [Python Environment Setup](#python-environment-setup)
4. [Agent Installation](#agent-installation)
5. [LLM API Setup](#llm-api-setup)
6. [Wallet Setup](#wallet-setup)
7. [Configuration](#configuration)
8. [Initial Testing](#initial-testing)
9. [Troubleshooting Setup Issues](#troubleshooting-setup-issues)

---

## Prerequisites Check

Before starting, verify you have:

### System Requirements
- [ ] Operating System: Linux, macOS, or Windows with WSL
- [ ] Python 3.9 or higher installed
- [ ] Git installed (for cloning repository)
- [ ] Text editor (vim, nano, VS Code, etc.)
- [ ] Terminal/command line access
- [ ] Stable internet connection

### Check Python Version

```bash
python3 --version
# Should output: Python 3.9.x or higher
```

If Python is not installed or version is too old:

**Ubuntu/Debian**:
```bash
sudo apt update
sudo apt install python3.10 python3.10-venv python3-pip
```

**macOS**:
```bash
brew install python@3.10
```

**Windows (WSL)**:
```bash
sudo apt update
sudo apt install python3.10 python3.10-venv python3-pip
```

### Check Git

```bash
git --version
# Should output: git version 2.x.x
```

If not installed:
```bash
# Ubuntu/Debian
sudo apt install git

# macOS
brew install git
```

---

## System Preparation

### 1. Choose Installation Directory

Pick a location for the agent. Examples:
- `~/trading-agent` (home directory)
- `/opt/trading-agent` (system-wide)
- `~/projects/polymarket-agent` (projects folder)

```bash
# Example: home directory
cd ~
```

### 2. Clone or Download Repository

**Option A: Using Git** (Recommended)
```bash
git clone <repository-url> polymarket-trading-agent
cd polymarket-trading-agent
```

**Option B: Download ZIP**
1. Download ZIP from repository
2. Extract to chosen directory
3. Open terminal in that directory

### 3. Verify Files

Check that all required files are present:

```bash
ls -la
```

You should see:
- `main.py` - Main entry point
- `requirements.txt` - Python dependencies
- `.env.example` - Configuration template
- `trading_agent/` directory with:
  - `__init__.py`
  - `config.py`
  - `polymarket_client.py`
  - `ai_agent.py`
  - `trader.py`

---

## Python Environment Setup

Using a virtual environment isolates dependencies and prevents conflicts.

### 1. Create Virtual Environment

**Linux/macOS**:
```bash
python3 -m venv .venv
```

**Windows (WSL)**:
```bash
python3 -m venv .venv
```

This creates a `.venv` directory with an isolated Python installation.

### 2. Activate Virtual Environment

**Linux/macOS**:
```bash
source .venv/bin/activate
```

**Windows (WSL)**:
```bash
source .venv/bin/activate
```

Your prompt should now show `(.venv)`:
```
(.venv) user@machine:~/polymarket-trading-agent$
```

**Important**: Always activate the virtual environment before running the agent.

### 3. Upgrade pip

```bash
pip install --upgrade pip
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

This installs:
- `py-clob-client` - Polymarket API client
- `python-dotenv` - Environment variable loading
- `openai` - OpenAI API client
- `anthropic` - Anthropic API client

**Expected output**:
```
Successfully installed py-clob-client-0.28.0 python-dotenv-1.0.0 openai-1.x.x anthropic-0.18.0 ...
```

### 5. Verify Installation

```bash
python -c "import py_clob_client; import openai; import anthropic; print('✓ All packages installed')"
```

Should output: `✓ All packages installed`

---

## Agent Installation

### 1. Set File Permissions

Ensure proper file permissions (Linux/macOS):

```bash
chmod 700 .  # Only you can access the directory
chmod 600 .env.example  # Protect config templates
chmod 755 main.py  # Make main script executable (optional)
```

### 2. Create Log Directory (Optional)

If you want logs in a specific location:

```bash
mkdir -p logs
```

Update `.env` later with: `LOG_FILE=logs/trading_agent.log`

---

## LLM API Setup

Choose your LLM provider and obtain an API key.

### Option A: OpenAI Setup

#### 1. Create OpenAI Account
- Visit [platform.openai.com](https://platform.openai.com)
- Sign up or log in
- Add payment method (Settings → Billing)

#### 2. Generate API Key
- Go to [API Keys](https://platform.openai.com/api-keys)
- Click "Create new secret key"
- Name it: `polymarket-trading-agent`
- **Copy the key immediately** (shown only once!)
- Format: `sk-proj-...` or `sk-...`

#### 3. Set Usage Limits (Recommended)
- Go to Settings → Limits
- Set monthly budget: $50-100 to start
- Enable email notifications at 50% and 90%

#### 4. Test API Key

```bash
# Replace with your actual key
export OPENAI_API_KEY="sk-..."

python3 << EOF
import openai
client = openai.OpenAI(api_key="$OPENAI_API_KEY")
response = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[{"role": "user", "content": "Hello"}]
)
print("✓ OpenAI API key is valid")
EOF
```

### Option B: Anthropic Setup

#### 1. Create Anthropic Account
- Visit [console.anthropic.com](https://console.anthropic.com)
- Sign up or log in
- Add payment method

#### 2. Generate API Key
- Go to [API Keys](https://console.anthropic.com/settings/keys)
- Click "Create Key"
- Name it: `polymarket-trading-agent`
- **Copy the key immediately**
- Format: `sk-ant-...`

#### 3. Test API Key

```bash
# Replace with your actual key
export ANTHROPIC_API_KEY="sk-ant-..."

python3 << EOF
import anthropic
client = anthropic.Anthropic(api_key="$ANTHROPIC_API_KEY")
response = client.messages.create(
    model="claude-3-sonnet-20240229",
    max_tokens=100,
    messages=[{"role": "user", "content": "Hello"}]
)
print("✓ Anthropic API key is valid")
EOF
```

### Option C: Mock Mode (No API Key)

For testing without LLM costs:
- No setup required
- Agent uses built-in heuristics
- Good for infrastructure testing
- Not suitable for actual trading

---

## Wallet Setup

You need a Polygon wallet with USDC for trading.

### Option 1: Create New Wallet (Recommended)

#### 1. Install web3 Library

```bash
pip install web3
```

#### 2. Generate Wallet

Create a file `generate_wallet.py`:

```python
from eth_account import Account
import secrets

# Generate random private key
priv = secrets.token_hex(32)
private_key = "0x" + priv
acct = Account.from_key(private_key)

print("=" * 70)
print("NEW WALLET GENERATED FOR POLYMARKET TRADING AGENT")
print("=" * 70)
print(f"Address:     {acct.address}")
print(f"Private Key: {private_key}")
print("=" * 70)
print("⚠️  SECURITY WARNINGS:")
print("   1. Save the private key in a secure location (encrypted backup)")
print("   2. Never share this key with anyone")
print("   3. Anyone with this key can access your funds")
print("   4. Use this wallet ONLY for the trading agent")
print("=" * 70)
```

Run it:
```bash
python generate_wallet.py
```

**Save the output securely!** You'll need both:
- **Address**: Where to send USDC
- **Private Key**: For the agent to trade

#### 3. Fund the Wallet

See [TRADING_GUIDE.md](./TRADING_GUIDE.md) for detailed funding instructions.

Quick summary:
1. Get USDC on Polygon network
2. Send to your wallet address
3. Verify on [polygonscan.com](https://polygonscan.com)

**Recommended starting amounts**:
- Testing: $50-100 USDC
- Active trading: $500-1000 USDC

### Option 2: Use Existing Wallet

If you have a MetaMask or other wallet:

#### Export Private Key from MetaMask

1. Open MetaMask browser extension
2. Click account menu (top right)
3. Select "Account Details"
4. Click "Show Private Key"
5. Enter your MetaMask password
6. Click to reveal and copy
7. Format should be: `0x...` (66 characters)

⚠️ **Use a dedicated wallet for the agent**, not your main wallet!

---

## Configuration

### 1. Create Configuration File

```bash
cp .env.example .env
```

### 2. Set File Permissions

```bash
chmod 600 .env  # Only you can read/write
```

### 3. Edit Configuration

Open `.env` in your text editor:

```bash
nano .env  # or vim, code, etc.
```

### 4. Configure LLM Provider

**For OpenAI**:
```bash
LLM_PROVIDER=openai
OPENAI_API_KEY=sk-proj-YOUR_KEY_HERE
LLM_MODEL=gpt-4o-mini  # or gpt-4 for better decisions
```

**For Anthropic**:
```bash
LLM_PROVIDER=anthropic
ANTHROPIC_API_KEY=sk-ant-YOUR_KEY_HERE
LLM_MODEL=claude-3-sonnet-20240229
```

**For Mock Mode (testing)**:
```bash
LLM_PROVIDER=mock
# No API key needed
```

### 5. Configure Polymarket Credentials

```bash
# REQUIRED: Your wallet's private key
POLYMARKET_PRIVATE_KEY=0xYOUR_PRIVATE_KEY_HERE

# Usually don't need these:
POLYMARKET_API_KEY=
POLYMARKET_API_SECRET=
POLYMARKET_API_PASSPHRASE=

# Keep these defaults:
POLYMARKET_HOST=https://clob.polymarket.com
POLYMARKET_CHAIN_ID=137
```

### 6. Select Market

Find a market on [polymarket.com](https://polymarket.com):

1. Browse markets
2. Click on a market you want to trade
3. Copy the market ID from URL or API

Example market IDs:
- Presidential election markets
- Economic indicator markets
- Cryptocurrency prediction markets

```bash
MARKET_ID=YOUR_MARKET_ID_HERE
```

**Tip**: Start with liquid, popular markets.

### 7. Configure Safety Limits

Start conservative:

```bash
DRY_RUN=true  # KEEP THIS TRUE FOR TESTING!

MAX_POSITION=0.5
MAX_NOTIONAL_PER_TRADE=50.0
MAX_DAILY_LOSS=200.0
MIN_BALANCE=500.0
MAX_TRADES_PER_HOUR=5
```

### 8. Configure Loop and Logging

```bash
LOOP_INTERVAL=60  # Check market every 60 seconds
MAX_ITERATIONS=0  # 0 = run forever

LOG_LEVEL=INFO  # or DEBUG for more detail
LOG_FILE=trading_agent.log
```

### 9. Configure Kill Switch

```bash
TRADING_KILL_SWITCH=0  # 0 = trading enabled

# Optional file-based kill switch:
KILL_SWITCH_FILE=killswitch.txt
```

### 10. Save Configuration

Save the file and exit your editor.

### 11. Verify Configuration

```bash
# Check that file exists and is readable
cat .env | head -20

# Verify private key format (should start with 0x, 66 chars total)
grep POLYMARKET_PRIVATE_KEY .env
```

---

## Initial Testing

### Test 1: Configuration Loading

```bash
python3 << EOF
from trading_agent.config import load_settings
settings = load_settings()
print(f"✓ Configuration loaded")
print(f"  Market ID: {settings.market_id}")
print(f"  LLM Provider: {settings.llm_provider}")
print(f"  Dry-run: {settings.dry_run}")
EOF
```

Expected output:
```
✓ Configuration loaded
  Market ID: <your-market-id>
  LLM Provider: openai (or anthropic/mock)
  Dry-run: True
```

### Test 2: LLM Connection

**For OpenAI**:
```bash
python3 << EOF
from trading_agent.config import load_settings
from trading_agent.ai_agent import AIAgent
settings = load_settings()
agent = AIAgent(settings)
decision = agent.get_decision({"last_price": 0.50})
print(f"✓ LLM connection successful")
print(f"  Decision: {decision.action.value}")
print(f"  Reasoning: {decision.reasoning}")
EOF
```

### Test 3: Dry-Run Execution

```bash
python main.py
```

**Expected output**:
```
2024-XX-XX XX:XX:XX - __main__ - INFO - Starting trading agent with market_id=<your-market-id>
2024-XX-XX XX:XX:XX - __main__ - INFO - Dry-run mode: True
2024-XX-XX XX:XX:XX - trading_agent.ai_agent - INFO - Initialized AI agent with provider: openai
2024-XX-XX XX:XX:XX - __main__ - INFO - === Trading cycle 1 ===
...
```

Let it run for 2-3 cycles (about 3-5 minutes), then press `Ctrl+C`.

### Test 4: Check Logs

```bash
cat trading_agent.log
```

Should see:
- Agent startup messages
- Trading cycles
- Decisions from AI
- Any warnings or errors

### Test 5: Kill Switch

Create kill switch file:
```bash
echo "0" > killswitch.txt
```

Update `.env`:
```bash
KILL_SWITCH_FILE=killswitch.txt
```

Start agent:
```bash
python main.py &
```

Activate kill switch:
```bash
echo "1" > killswitch.txt
```

Check logs - should see "Kill switch activated" messages.

Stop agent:
```bash
pkill -f main.py
```

---

## Troubleshooting Setup Issues

### Issue: Python version too old

**Solution**:
```bash
# Ubuntu/Debian
sudo apt install python3.10 python3.10-venv

# Update alternatives
sudo update-alternatives --install /usr/bin/python3 python3 /usr/bin/python3.10 1
```

### Issue: pip install fails

**Solution 1 - Update pip**:
```bash
python3 -m pip install --upgrade pip
```

**Solution 2 - Install build tools**:
```bash
# Ubuntu/Debian
sudo apt install python3-dev build-essential

# macOS
xcode-select --install
```

### Issue: Module not found after install

**Solution**:
```bash
# Ensure virtual environment is activated
source .venv/bin/activate

# Reinstall
pip install -r requirements.txt

# Verify
pip list | grep py-clob-client
```

### Issue: .env file not found

**Solution**:
```bash
# Copy from example
cp .env.example .env

# Verify
ls -la .env
```

### Issue: Permission denied errors

**Solution**:
```bash
# Fix permissions
chmod 700 .
chmod 600 .env
chmod 755 main.py

# If running as different user
sudo chown -R $USER:$USER .
```

### Issue: Private key invalid

**Error**: "Invalid private key format"

**Solution**:
- Ensure key starts with `0x`
- Should be exactly 66 characters
- No spaces or newlines
- Test with:
```bash
python3 << EOF
from eth_account import Account
key = "0x..."  # Your key
try:
    acct = Account.from_key(key)
    print(f"✓ Valid key, address: {acct.address}")
except Exception as e:
    print(f"✗ Invalid key: {e}")
EOF
```

### Issue: LLM API errors

**Error**: "Authentication failed" or "Invalid API key"

**Solution**:
- Copy key again from provider dashboard
- Check for extra spaces or characters
- Verify account has credits/payment method
- Test directly:
```bash
curl https://api.openai.com/v1/models \
  -H "Authorization: Bearer YOUR_KEY_HERE"
```

### Issue: Cannot connect to Polymarket

**Error**: "Connection refused" or "Network error"

**Solution**:
- Check internet connection: `ping polymarket.com`
- Verify POLYMARKET_HOST: `https://clob.polymarket.com`
- Check firewall settings
- Try curl: `curl https://clob.polymarket.com`

### Issue: High CPU or memory usage

**Solution**:
- Increase `LOOP_INTERVAL` to reduce frequency
- Use cheaper LLM model (`gpt-4o-mini`)
- Check for runaway processes: `htop`

---

## Next Steps

After successful setup:

1. **Read TRADING_GUIDE.md** - Learn how to fund wallet and go live
2. **Test in Dry-Run Mode** - Run for 24-48 hours
3. **Monitor Logs** - Review decisions and behavior
4. **Adjust Configuration** - Tune parameters based on observations
5. **Start with Small Capital** - When ready, fund with $50-100
6. **Monitor Closely** - Watch first live trades carefully

---

## Quick Reference Commands

```bash
# Activate environment
source .venv/bin/activate

# Run agent
python main.py

# Run in background
nohup python main.py > output.log 2>&1 &

# Check if running
ps aux | grep main.py

# View logs in real-time
tail -f trading_agent.log

# Stop agent
# Press Ctrl+C (if in foreground)
# Or: pkill -f main.py

# Activate kill switch
echo "1" > killswitch.txt

# Deactivate kill switch
echo "0" > killswitch.txt
```

---

## Support

If you encounter issues not covered here:

1. Check the main [README.md](./README.md) troubleshooting section
2. Review logs for specific error messages
3. Search GitHub issues
4. Ask in community channels (if available)

---

**You're all set! The agent is ready for testing.** 🚀

Remember: Always test thoroughly in dry-run mode before risking real funds!
