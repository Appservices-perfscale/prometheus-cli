# Quickstart: Prometheus Data Analysis CLI

## Prerequisites

- Python 3.11+
- uv (package manager)
- Access to a Prometheus-compatible endpoint (optional for analyze/
  correlate)
- `oc` CLI (optional, for automatic token retrieval)

## Setup

```bash
# Clone and install
git clone <repo-url>
cd prometheus-cli
uv sync

# Verify installation
uv run prometheus-cli --help
```

## Validation Scenarios

### 1. Query and Export (US1)

```bash
# Basic query with CSV + graph export
uv run prometheus-cli query \
  --url http://localhost:9090 \
  --query 'up' \
  --interval 1h \
  --csv data.csv \
  --graph graph.png

# Expected: key-value summary on stdout, data.csv and graph.png created
```

**Verify**:
- stdout shows `series:` and `mean:` lines
- `data.csv` exists with `timestamp` + series columns
- `graph.png` exists and shows time-series plot

```bash
# Query from file, no file output
echo 'rate(http_requests_total[5m])' > query.txt
uv run prometheus-cli query \
  --url http://localhost:9090 \
  --query @query.txt \
  --start 2026-06-25T00:00:00Z \
  --end 2026-06-25T06:00:00Z \
  --downsample 1h

# Expected: hourly downsampled summary on stdout only
```

### 2. Analyze CSV (US2)

```bash
# Full statistics
uv run prometheus-cli analyze data.csv

# Expected: per-series stats (min, max, mean, median, stdev, p95, p99)
```

```bash
# Downsampled analysis
uv run prometheus-cli analyze data.csv --downsample 15m

# Expected: per-15-minute-bucket stats for each series
```

### 3. Correlate Datasets (US3)

```bash
# Export two metrics
uv run prometheus-cli query \
  --url http://localhost:9090 \
  --query 'node_cpu_seconds_total{mode="idle"}' \
  --interval 24h --csv cpu.csv

uv run prometheus-cli query \
  --url http://localhost:9090 \
  --query 'node_memory_MemAvailable_bytes' \
  --interval 24h --csv mem.csv

# Correlate
uv run prometheus-cli correlate cpu.csv mem.csv

# Expected: coefficient, p_value on stdout
```

```bash
# With lag detection
uv run prometheus-cli correlate cpu.csv mem.csv --lag

# Expected: coefficient, p_value, lag_offset, lag_seconds, lag_coefficient
```

### 4. Auth with Token (Global)

```bash
# Explicit token
uv run prometheus-cli --token "sha256~abc123" query \
  --url https://thanos.example.com --query 'up' --interval 1h

# Auto-token via oc (OpenShift)
uv run prometheus-cli query \
  --url https://thanos.example.com --query 'up' --interval 1h
# Runs `oc whoami -t` automatically if --token omitted
```

## Running Tests

```bash
uv run pytest
uv run ruff check src/ tests/
uv run mypy src/
```
