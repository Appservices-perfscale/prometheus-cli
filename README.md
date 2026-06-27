# prometheus-cli

CLI tool for querying Prometheus/Thanos, analyzing time-series data, and computing correlations. Designed for AI agent consumption.

## Install

```bash
uv tool install -e .
```

## Usage

```bash
# Query Prometheus and export data
prometheus-cli query --url http://localhost:9090 --query 'up' --interval 1h --csv data.csv --graph graph.png

# Analyze exported CSV
prometheus-cli analyze data.csv

# Correlate two datasets
prometheus-cli correlate file1.csv file2.csv --lag
```

## Development

```bash
# First-time setup (installs Python, pre-commit hooks)
make bootstrap

# Run tests
make test

# Run all checks (ruff, ruff-format, bandit, gitleaks, trailing whitespace...)
make check-all
```

`make test` and `make check-all` are the preferred way to validate changes during development.
