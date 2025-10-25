# Trading Guide - Polymarket AI Trading Agent

This guide explains how to fund your agent wallet, launch the agent in dry-run and live modes, monitor performance, and manage operations safely. Read carefully before deploying real capital.

## Table of Contents

1. [Funding Overview](#funding-overview)
2. [Wallet Management](#wallet-management)
3. [Funding the Agent](#funding-the-agent)
4. [Switching from Dry-Run to Live Trading](#switching-from-dry-run-to-live-trading)
5. [Daily Operations Checklist](#daily-operations-checklist)
6. [Monitoring & Performance Tracking](#monitoring--performance-tracking)
7. [Withdrawing Funds](#withdrawing-funds)
8. [Emergency Procedures](#emergency-procedures)
9. [Risk Management Tips](#risk-management-tips)
10. [Operational FAQ](#operational-faq)

---

## Funding Overview

Polymarket runs on the **Polygon** blockchain and uses **USDC** (USD Coin) as the base trading currency. To trade live:

1. Create or import a Polygon wallet (private key required)
2. Fund the wallet with USDC (and a small amount of MATIC for gas)
3. Configure the agent with the private key and market ID
4. Start in dry-run mode, then switch to live when ready

⚠️ **Always start with small amounts** and test thoroughly in dry-run mode.

---

## Wallet Management

### Wallet Requirements
- Must be a Polygon-compatible wallet
- Private key must be accessible (for the agent)
- Should be dedicated to the agent (don't use personal wallet)
- Needs sufficient USDC and MATIC for operations

### Recommended Wallet Setup

1. **Generate a new wallet** (See `SETUP_GUIDE.md`, wallet section)
2. **Record the private key** securely (offline, encrypted backups)
3. **Import wallet into MetaMask** (optional for manual management)
4. **Fund with USDC and MATIC** (instructions below)

### Security Best Practices
- Never share your private key
- Store `.env` with `chmod 600`
- Use a hardware wallet for long-term storage of large funds
- Keep only necessary funds in agent wallet
- Rotate wallets periodically

---

## Funding the Agent

### Step 1: Acquire USDC for Polygon

#### Option A: Centralized Exchange (Recommended)

1. Buy USDC on an exchange that supports Polygon withdrawals (e.g., Binance, Crypto.com)
2. Withdraw USDC to your agent's wallet address
   - Network: **Polygon (MATIC)**
   - Address: Your agent wallet

#### Option B: Bridge from Ethereum (if you already have USDC)

1. Visit the official [Polygon Bridge](https://wallet.polygon.technology/bridge)
2. Connect your Ethereum wallet (MetaMask)
3. Select USDC to bridge to Polygon
4. Confirm transaction in MetaMask (Ethereum gas fees apply)
5. Wait for funds to arrive on Polygon (few minutes)

#### Option C: Fiat On-Ramp (Credit Card)

1. Use services like [Transak](https://transak.com) or [MoonPay](https://www.moonpay.com)
2. Buy USDC directly on Polygon network
3. Higher fees, but convenient

### Step 2: Fund with MATIC (for Gas)

Polygon transactions require small amounts of MATIC:

- Send 0.1 - 0.5 MATIC to agent wallet
- Enough for hundreds of transactions
- Obtain from exchanges or bridges (same as USDC)

### Step 3: Verify Balances

#### Option A: PolygonScan

1. Visit [https://polygonscan.com/address/your_wallet_address](https://polygonscan.com/address/your_wallet_address)
2. Check under "Token Holdings" for USDC balance
3. Check for MATIC balance

#### Option B: MetaMask

1. Add Polygon network (if not already)
2. Import private key to MetaMask (testing only)
3. View balances directly

#### Option C: Python Script

```python
from py_clob_client.client import ClobClient

client = ClobClient(
    host="https://clob.polymarket.com",
    key="0x...",  # Replace with your private key
    chain_id=137
)

balance = client.get_balance()
print(f"USDC balance: ${balance}")
```

### Recommended Starting Amounts

| Phase            | Suggested USDC | Notes                                 |
|------------------|----------------|----------------------------------------|
| Dry-run testing  | $0             | No funds needed (simulated trades)     |
| Live smoke test  | $50 - $100     | Verify execution with minimal risk     |
| Small deployment | $200 - $500    | Observe performance over several days  |
| Active trading   | $1,000 - $5,000| Requires diligent monitoring            |

**Never trade more than you can afford to lose.**

---

## Switching from Dry-Run to Live Trading

1. **Complete the Setup Guide** and ensure agent operates flawlessly in dry-run mode for at least 24 hours
2. **Fund wallet** with USDC and MATIC
3. **Review `.env`**:
   - Set `DRY_RUN=false`
   - Double-check `MARKET_ID`
   - Ensure `MAX_DAILY_LOSS`, `MAX_NOTIONAL_PER_TRADE` are appropriate
4. **Restart agent**:

```bash
source .venv/bin/activate
python main.py
```

5. **Verify live mode**:
   - Logs show `Dry-run mode: False`
   - Trades reflected on Polymarket dashboard
   - Wallet balances change accordingly

6. **Monitor closely** during first few hours of live trading:
   - Watch logs in real-time (`tail -f trading_agent.log`)
   - Verify orders executed as expected
   - Check Polymarket for positions

7. **Revert to dry-run quickly if needed**:
   - Press `Ctrl+C` to stop agent
   - Set `DRY_RUN=true` in `.env`
   - Restart agent

---

## Daily Operations Checklist

### Start of Day
- [ ] Ensure server or computer is running
- [ ] Activate virtual environment: `source .venv/bin/activate`
- [ ] Check `.env` for correct settings
- [ ] Verify kill switch file is set to "0"
- [ ] Check wallet balances (USDC & MATIC)
- [ ] Start agent: `python main.py`
- [ ] Monitor first few cycles (logs)

### During Operation
- [ ] Monitor logs periodically (`tail -f trading_agent.log`)
- [ ] Verify trades on Polymarket dashboard
- [ ] Track LLM usage (costs) via provider dashboard
- [ ] Check `MAX_DAILY_LOSS` not breached
- [ ] Adjust kill switch file if needed (`echo "1" > killswitch.txt`)

### End of Day
- [ ] Review trading log for errors or unusual behavior
- [ ] Check wallet balance and positions
- [ ] Optionally stop agent overnight: `Ctrl+C`
- [ ] Backup logs and configuration (optional)
- [ ] Update performance tracker (spreadsheet or script)

### Weekly Tasks
- [ ] Review cumulative performance (PnL, win rate)
- [ ] Rotate API keys (if necessary)
- [ ] Update `MAX_DAILY_LOSS` based on risk tolerance
- [ ] Analyze trades for strategy improvement
- [ ] Evaluate new markets to trade

---

## Monitoring & Performance Tracking

### Real-Time Monitoring

```bash
# View logs in real-time
tail -f trading_agent.log

# Filter for trades
grep "Execution result" trading_agent.log

# Filter for errors
grep "ERROR" trading_agent.log
```

### Key Metrics to Track

| Metric                 | Description                                       | Source              |
|------------------------|---------------------------------------------------|---------------------|
| Trades per day         | Number of executed trades                         | Log analysis        |
| Buy vs Sell ratio      | Number of buy vs sell decisions                   | Log analysis        |
| Average position size  | Typical position size in contracts or $ value    | Log analysis        |
| Win rate               | Percentage of profitable trades                   | Manual/analytics    |
| Realized PnL           | Profit/loss from closed positions                 | Manual/Polymarket   |
| Max drawdown           | Largest peak-to-trough decline                    | Manual/analytics    |
| LLM costs              | API costs incurred                                | Provider dashboard  |

### Log Analysis Script (Example)

```python
import json
from collections import Counter

log_file = "trading_agent.log"

trades = 0
errors = 0
actions = Counter()

with open(log_file) as f:
    for line in f:
        if "Decision for market" in line:
            if "action=buy" in line:
                actions["buy"] += 1
            elif "action=sell" in line:
                actions["sell"] += 1
            else:
                actions["hold"] += 1
        if "Execution result" in line:
            trades += 1
        if "ERROR" in line:
            errors += 1

print(f"Total decisions: {sum(actions.values())}")
print(f"  Buy: {actions['buy']}")
print(f"  Sell: {actions['sell']}")
print(f"  Hold: {actions['hold']}")
print(f"Trades executed: {trades}")
print(f"Errors/Warnings: {errors}")
```

### Performance Tracking Template

Record trades in a spreadsheet with columns:
- Date/Time
- Market ID
- Direction (Buy/Sell)
- Size
- Price
- Confidence Score
- Result (Win/Loss)
- Profit/Loss ($)
- Notes/Reasoning

### Alerts & Notifications

Set up notifications for critical events:
- Daily loss limit reached
- Kill switch activated
- API errors
- No trades executed in 24 hours
- Large balance changes

**Example Slack Alert**:
```python
import requests

SLACK_WEBHOOK = "https://hooks.slack.com/services/..."

def send_alert(message):
    requests.post(SLACK_WEBHOOK, json={"text": message})
```

---

## Withdrawing Funds

When you want to move funds out of the agent wallet:

### Option 1: Using MetaMask

1. Import the agent's private key into MetaMask
2. Switch to Polygon network
3. Send USDC to your main wallet or exchange
4. Send MATIC if needed

### Option 2: Python Script (Direct Transfer)

```python
from web3 import Web3
from eth_account import Account

# Configuration
w3 = Web3(Web3.HTTPProvider('https://polygon-rpc.com'))
private_key = "0x..."  # Agent's private key
recipient = "0x..."    # Destination address

# USDC contract on Polygon
USDC_CONTRACT = "0x2791Bca1f2de4661ED88A30C99A7a9449Aa84174"
ERC20_ABI = [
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

account = Account.from_key(private_key)
usdc = w3.eth.contract(address=USDC_CONTRACT, abi=ERC20_ABI)

amount = w3.to_wei(100, 'mwei')  # 100 USDC (6 decimals)
nonce = w3.eth.get_transaction_count(account.address)

transaction = usdc.functions.transfer(recipient, amount).build_transaction({
    'from': account.address,
    'nonce': nonce,
    'gas': 100000,
    'gasPrice': w3.eth.gas_price
})

signed_txn = account.sign_transaction(transaction)
transaction_hash = w3.eth.send_raw_transaction(signed_txn.rawTransaction)

print(f"Transaction sent: https://polygonscan.com/tx/{transaction_hash.hex()}")
```

### Option 3: Send to Exchange

1. Copy your exchange's Polygon USDC deposit address
2. Send USDC from agent wallet to exchange
3. Sell or convert as desired

---

## Emergency Procedures

### Immediate Stop (Emergency)

1. **Activate Kill Switch**:
```bash
echo "1" > killswitch.txt
```

2. **Stop Agent**:
```bash
# If running in foreground:
Ctrl+C

# If running in background:
pkill -f main.py
```

3. **Assess Situation**:
- Check logs for errors
- Verify wallet balances
- Confirm no unwanted positions

4. **Withdraw Funds** (if compromised)
- Transfer USDC to safe wallet
- Transfer MATIC
- Rotate wallet and update `.env`

### AI Misbehavior

If LLM makes irrational decisions:
- Activate kill switch
- Increase `LOOP_INTERVAL`
- Set `MAX_TRADES_PER_HOUR` lower
- Adjust prompt in `ai_agent.py`
- Temporarily switch to mock mode

### API Outage
- Agent may fail to fetch market data or submit orders
- Monitor logs for repeated errors
- Enable kill switch if outage persists
- Resume after service restoration

### Large Loss Detected
- Ensure `MAX_DAILY_LOSS` triggered correctly
- Review trades to identify cause
- Adjust risk parameters
- Consider pausing agent for rest of day

---

## Risk Management Tips

- Start with conservative limits (`MAX_NOTIONAL_PER_TRADE=50`, `MAX_DAILY_LOSS=200`)
- Increase limits gradually as confidence grows
- Diversify markets (run multiple agents with separate wallets)
- Track performance metrics regularly
- Rotate API keys and wallets periodically
- Keep only necessary funds in trading wallet
- Have a clear plan for withdrawing profits
- Maintain offline backups of private keys and configuration

### Example Risk Profiles

**Conservative**:
```env
MAX_POSITION=0.5
MAX_NOTIONAL_PER_TRADE=50
MAX_DAILY_LOSS=150
MAX_TRADES_PER_HOUR=5
LOOP_INTERVAL=120
```

**Moderate**:
```env
MAX_POSITION=1.0
MAX_NOTIONAL_PER_TRADE=150
MAX_DAILY_LOSS=400
MAX_TRADES_PER_HOUR=10
LOOP_INTERVAL=60
```

**Aggressive**:
```env
MAX_POSITION=3.0
MAX_NOTIONAL_PER_TRADE=500
MAX_DAILY_LOSS=1000
MAX_TRADES_PER_HOUR=20
LOOP_INTERVAL=30
```

**Always match your configuration to your risk tolerance.**

---

## Operational FAQ

### How often should I monitor the agent?
- **First week**: Every hour
- **After stabilization**: Several times per day
- **Automated alerts**: Recommended for 24/7 monitoring

### How do I know if a trade executed?
- Check logs for `Execution result: status=FILLED`
- Verify on Polymarket dashboard
- Confirm wallet balance change

### What happens if the agent crashes?
- `main.py` catches most exceptions and continues
- If fatal, process stops
- Use systemd or supervisor to auto-restart
- Check logs for root cause

### Can I run agent on a VPS?
Yes, recommended setup:
- 1 vCPU, 2GB RAM, 20GB SSD
- Ubuntu 22.04 LTS
- Configure firewall (allow SSH only)
- Use `tmux`, `screen`, or `systemd`

### How much does it cost to operate?
- LLM API costs (majority): depends on frequency and model
  - `gpt-4o-mini`: ~$0.01 per decision
  - `gpt-4`: ~$0.03 per decision
  - `claude-3-sonnet`: ~$0.015 per decision
- Polygon gas: ~$0.005 per trade (negligible)
- Server costs (if VPS): $5-20/month

### Can I pause trading without stopping the agent?
Yes, use kill switch file:
```bash
echo "1" > killswitch.txt  # Pause trading
# Agent continues monitoring but won't execute trades

# Resume:
echo "0" > killswitch.txt
```

### How do I change markets?
1. Stop agent: `Ctrl+C`
2. Update `MARKET_ID` in `.env`
3. Restart agent
4. Monitor first few cycles for new market behavior

### What happens when the market resolves?
- Agent should detect resolved markets (future enhancement)
- Currently, manually stop trading before resolution
- Use calendar reminders for important resolution dates

---

## Final Reminders

- Test extensively in dry-run before live trading
- Start with small amounts and scale gradually
- Monitor logs and performance daily
- Keep security a top priority (private keys, API keys)
- Use kill switch to pause trading at first sign of trouble
- Document all operations for future reference

**Trade responsibly and always be prepared to intervene.**

For setup instructions, refer back to [SETUP_GUIDE.md](./SETUP_GUIDE.md).

For full system documentation, see the main [README.md](./README.md).

Stay safe and happy trading! 🚀
