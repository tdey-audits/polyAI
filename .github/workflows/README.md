# GitHub Actions Workflows

## CI Workflow (`ci.yml`)

This workflow runs on every pull request and push to main/master/develop branches.

### Jobs

1. **lint**: Runs `ruff check .` to ensure code quality
2. **typecheck**: Runs `mypy trading_agent/` for type safety
3. **test**: Executes both unit and integration test suites with coverage reporting
4. **docker**: Builds the Docker image to validate the Dockerfile

### Running Locally

You can replicate the CI checks locally before pushing:

```bash
# Lint
ruff check .

# Type check
mypy trading_agent/

# Unit tests
pytest -m unit --cov=trading_agent

# Integration tests
pytest -m integration --cov=trading_agent --cov-append

# Docker build
docker build -t trading-agent:latest .
```

### Coverage Reports

Coverage reports are automatically uploaded to Codecov when tests complete. Badge can be added to README if Codecov is configured.
