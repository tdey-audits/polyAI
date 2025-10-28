# MVP Trading Agent

A minimal Python trading agent template for experimenting with Polymarket's CLOB and large language models (LLMs). The goal of this scaffold is to provide a safe starting point with centralized configuration, logging, and clear extension points for real trading logic.

## Features

- Centralized configuration via `trading_agent.config` with `.env` loading
- Structured logging to both stdout and an optional log file
- Polymarket client wrapper ready for integration with [`py-clob-client`](https://github.com/Polymarket/py-clob-client)
- Simple AI agent interface that supports OpenAI, Anthropic, or mock decisions
- Risk checks for max position, notional per trade, daily loss, and trade rate limits
- Dry-run mode enabled by default for safe experimentation
- Matching engine for identifying cross-market arbitrage opportunities
- Arbitrage analyzer and execution planner
- Comprehensive test harness with unit and integration tests

## Getting Started

### 1. Set up a Python environment

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

For development, install additional testing dependencies:

```bash
pip install -r requirements-dev.txt
```

### 2. Configure environment variables

Copy the example environment file and fill in the required secrets:

```bash
cp .env.example .env
```

Edit `.env` and provide the following values:

- **LLM credentials** – Provide `OPENAI_API_KEY` or `ANTHROPIC_API_KEY` (or a generic `LLM_API_KEY`). Leave them empty to run in mock mode.
- **Polymarket credentials** – `POLYMARKET_PRIVATE_KEY` is required for live trading. API key/secret/passphrase are optional depending on your access level.
- **Trading limits** – Review `MAX_POSITION`, `MAX_NOTIONAL_PER_TRADE`, `MAX_DAILY_LOSS`, and `MAX_TRADES_PER_HOUR` to match your risk tolerance.
- **Market selection** – Set `MARKET_ID` to the Polymarket market you intend to watch/trade.
- **Safety toggles** – Keep `DRY_RUN=true` until you are confident in the strategy. Configure `TRADING_KILL_SWITCH` or `KILL_SWITCH_FILE` to provide emergency stop controls.

The full list of variables is documented in `.env.example`.

### 3. Run the agent

```bash
python main.py
```

The scaffold runs a simple trading loop:

1. Load settings and initialize logging
2. Fetch a market snapshot (real data when `py-clob-client` is configured, otherwise a stub payload)
3. Request a decision from the AI agent (OpenAI, Anthropic, or mock heuristics)
4. Apply safety checks and, if permitted, execute or simulate an order
5. Sleep for the configured interval and repeat

All activity is logged to the console and (optionally) `trading_agent.log` according to your `.env` settings.

## Testing Strategy

This project implements a comprehensive testing strategy with unit and integration tests.

### Running Tests

Execute all tests:

```bash
pytest
```

Run only unit tests:

```bash
pytest -m unit
```

Run only integration tests:

```bash
pytest -m integration
```

Run tests with coverage reporting:

```bash
pytest --cov=trading_agent --cov-report=term-missing
```

Skip slow tests:

```bash
pytest -m "not slow"
```

### Test Organization

- **Unit tests** (`tests/unit/`): Test individual modules in isolation
  - `test_config.py`: Configuration loading and kill switch logic
  - `test_clients.py`: Exchange payload normalization
  - `test_polymarket_client.py`: Polymarket API client wrapper
  - `test_ai_agent.py`: AI decision-making logic
  - `test_trader.py`: Risk management and execution
  - `test_matching.py`: Market opportunity matching
  - `test_arbitrage.py`: Arbitrage strategy analysis
  - `test_execution.py`: Execution planning

- **Integration tests** (`tests/integration/`): End-to-end testing with real services
  - `test_paper_trading_pipeline.py`: Complete paper trading flow with mocked exchanges, Postgres, and Redis

### Test Fixtures

The test suite includes:

- **Docker services**: Temporary Postgres and Redis containers via `testcontainers` for realistic integration testing
- **Sample payloads** (`tests/fixtures/`):
  - `polymarket_sample.json`: Example Polymarket market data
  - `kalshi_sample.json`: Example Kalshi market data
  - `refresh_payloads.py`: Utility to update fixtures from live exchanges

To refresh fixtures with real data:

```bash
python tests/fixtures/refresh_payloads.py polymarket <MARKET_ID>
python tests/fixtures/refresh_payloads.py kalshi <MARKET_ID>
```

Set `POLYMARKET_API_KEY` or `KALSHI_API_KEY` environment variables if authentication is required.

### Coverage Reports

Coverage reports are generated in multiple formats:

- **Terminal**: Shows missing lines during test runs
- **HTML**: Open `htmlcov/index.html` in a browser for detailed coverage visualization
- **XML**: Used by CI/CD for coverage tracking

### Static Analysis and Type Checking

This project uses `ruff` for linting and `mypy` for type checking.

Run linting:

```bash
ruff check .
```

Auto-fix linting issues:

```bash
ruff check --fix .
```

Run type checking:

```bash
mypy trading_agent/
```

Configuration for these tools is in `pyproject.toml`.

## Docker

Build the Docker image:

```bash
docker build -t trading-agent:latest .
```

Run the container:

```bash
docker run --env-file .env trading-agent:latest
```

## Safety Guidelines

- **Always test in dry-run mode first.** Set `DRY_RUN=true` until you fully understand the behaviour of the agent and Polymarket's APIs.
- **Use conservative limits.** The defaults in `.env.example` are intentionally small. Update them gradually as you gain confidence.
- **Monitor logs.** Review the output to ensure decisions and executions align with expectations.
- **Enable a kill switch.** Use either the `TRADING_KILL_SWITCH` environment flag or point `KILL_SWITCH_FILE` to a file whose contents can trigger an immediate stop.
- **Handle secrets securely.** Never commit `.env` or private keys to source control.

## Extending the Scaffold

- Replace the heuristic logic in `trading_agent.ai_agent.AIAgent._get_mock_decision` with your own strategy or connect to your preferred LLM provider.
- Implement richer market data retrieval in `trading_agent.polymarket_client.PolymarketClient.fetch_market_snapshot` using the official Polymarket SDK.
- Enhance risk management within `trading_agent.trader.Trader` to incorporate account balances, realized PnL, or custom risk models.
- Extend matching and arbitrage modules to implement more sophisticated cross-market strategies.

## Continuous Integration

The project includes a GitHub Actions workflow that runs on every pull request:

- Linting with `ruff`
- Type checking with `mypy`
- Unit and integration test suites
- Coverage reporting
- Docker image build validation

See `.github/workflows/ci.yml` for details.

## Troubleshooting

- Missing dependencies? Ensure you installed the packages from `requirements.txt` inside your virtual environment.
- py-clob-client errors? Verify that your Polymarket credentials are correct and that your IP has access to the API.
- Logging not appearing? Confirm that `LOG_LEVEL` and `LOG_FILE` are set as expected in your `.env` file.
- Test failures? Ensure Docker is running for integration tests that require Postgres/Redis containers.

## Disclaimer

This project is a starting point for experimentation. You are responsible for ensuring compliance with local regulations, exchange terms of service, and prudent risk management practices before deploying any automated trading strategy.
