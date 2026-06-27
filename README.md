# prometheus-cli

CLI tool for querying Prometheus/Thanos, analyzing time-series data, and computing correlations. Designed for AI agent consumption.

## Install

```bash
uv sync
```

## Usage

```bash
# Query Prometheus and export data
uv run prometheus-cli query --url http://localhost:9090 --query 'up' --interval 1h --csv data.csv --graph graph.png

# Analyze exported CSV
uv run prometheus-cli analyze data.csv

# Correlate two datasets
uv run prometheus-cli correlate file1.csv file2.csv --lag
```

## Development

```bash
uv run pytest
uv run ruff check src/ tests/
uv run mypy src/
```
