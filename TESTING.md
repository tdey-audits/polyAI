# Testing Guide

This document provides detailed information about the test infrastructure for the Trading Agent project.

## Quick Start

```bash
# Install dependencies
pip install -r requirements-dev.txt

# Run all tests
pytest

# Run only unit tests
pytest -m unit

# Run only integration tests
pytest -m integration

# Run with coverage report
pytest --cov=trading_agent --cov-report=html
```

## Test Structure

```
tests/
├── conftest.py                       # Shared fixtures
├── unit/                             # Unit tests (fast, isolated)
│   ├── test_config.py               # Configuration and settings
│   ├── test_clients.py              # Exchange payload normalization
│   ├── test_polymarket_client.py    # Polymarket client wrapper
│   ├── test_ai_agent.py             # AI decision logic
│   ├── test_trader.py               # Trading orchestration and risk
│   ├── test_matching.py             # Market matching engine
│   ├── test_arbitrage.py            # Arbitrage analysis
│   └── test_execution.py            # Execution planning
├── integration/                      # Integration tests (slower, E2E)
│   └── test_paper_trading_pipeline.py  # Full paper trading workflow
└── fixtures/                         # Sample data and utilities
    ├── polymarket_sample.json       # Example Polymarket payload
    ├── kalshi_sample.json           # Example Kalshi payload
    └── refresh_payloads.py          # Script to update sample data
```

## Test Fixtures

### Docker Services

Integration tests use `testcontainers` to spin up temporary services:

- **PostgreSQL**: For testing persistence of trade execution history
- **Redis**: For testing caching and real-time state management

These services are automatically managed per test session.

### Sample Exchange Payloads

The `tests/fixtures/` directory contains real-world examples:

- `polymarket_sample.json`: Polymarket market data structure
- `kalshi_sample.json`: Kalshi market data structure

Update these fixtures with fresh data using:

```bash
python tests/fixtures/refresh_payloads.py polymarket <MARKET_ID>
python tests/fixtures/refresh_payloads.py kalshi <MARKET_ID>
```

Set API keys via environment if needed:
- `POLYMARKET_API_KEY`
- `KALSHI_API_KEY`

### Shared Fixtures

The `tests/conftest.py` file defines fixtures available to all tests:

- `postgres_container`: Session-scoped PostgreSQL container
- `redis_container`: Session-scoped Redis container
- `postgres_connection`: PostgreSQL connection string
- `redis_connection`: Redis connection string
- `polymarket_sample_payload`: Loaded Polymarket JSON
- `kalshi_sample_payload`: Loaded Kalshi JSON
- `mock_settings`: Pre-configured Settings object for testing

## Code Quality Tools

### Linting (ruff)

```bash
# Check for issues
ruff check .

# Auto-fix issues
ruff check --fix .
```

Configuration is in `pyproject.toml` under `[tool.ruff]`.

### Type Checking (mypy)

```bash
mypy trading_agent/
```

Configuration is in `pyproject.toml` under `[tool.mypy]`.

## Coverage Reports

Coverage is tracked automatically during test runs. Reports are generated in three formats:

1. **Terminal**: Inline coverage summary with missing line numbers
2. **HTML**: Open `htmlcov/index.html` for visual, line-by-line coverage
3. **XML**: `coverage.xml` for CI/CD integration

Target coverage: **>75%** overall, with critical modules at **>90%**.

## Continuous Integration

The CI workflow (`.github/workflows/ci.yml`) runs on every pull request:

1. **Lint**: `ruff check .`
2. **Type Check**: `mypy trading_agent/`
3. **Unit Tests**: `pytest -m unit`
4. **Integration Tests**: `pytest -m integration`
5. **Docker Build**: Validates `Dockerfile`

All checks must pass before merging.

## Writing Tests

### Unit Test Example

```python
import pytest
from trading_agent.config import Settings

@pytest.mark.unit
def test_my_feature(mock_settings: Settings) -> None:
    """Test description."""
    # Arrange
    ...
    # Act
    ...
    # Assert
    assert ...
```

### Integration Test Example

```python
import pytest

@pytest.mark.integration
@pytest.mark.asyncio
async def test_my_workflow(
    postgres_connection,
    redis_connection,
    polymarket_sample_payload
) -> None:
    """Test end-to-end flow."""
    # Use real-ish services
    ...
```

### Markers

- `@pytest.mark.unit`: Fast, isolated tests
- `@pytest.mark.integration`: Slower, multi-component tests
- `@pytest.mark.slow`: Tests that may take >5 seconds

## Troubleshooting

**Docker not running?**
Integration tests require Docker. Start Docker Desktop or the Docker daemon.

**Import errors?**
Ensure dependencies are installed: `pip install -r requirements-dev.txt`

**Stale cache?**
Clear pytest cache: `rm -rf .pytest_cache/`

**Coverage not matching?**
Delete coverage artifacts: `rm -rf .coverage htmlcov/ coverage.xml`
