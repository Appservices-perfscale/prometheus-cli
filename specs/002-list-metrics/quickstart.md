# Quickstart: List Metrics

## Prerequisites

- Python 3.11+
- `uv tool install -e .` (or `pip install -e .`)
- Access to a running Prometheus instance

## Validation Scenarios

### 1. List all metrics (P1 — core)

```bash
prometheus-cli metrics --url http://localhost:9090
```

**Expected**: Tabular output with metric name, type, help columns. Sorted alphabetically. Header shows url and total count.

### 2. Filter metrics (P2)

```bash
prometheus-cli metrics --url http://localhost:9090 --filter "http"
```

**Expected**: Only metrics with "http" in name shown. Header shows filter value and filtered count.

### 3. No matches filter

```bash
prometheus-cli metrics --url http://localhost:9090 --filter "nonexistent_xyz_12345"
```

**Expected**: Message "No metrics found matching \"nonexistent_xyz_12345\"." Exit code 0.

### 4. Export to CSV (P3)

```bash
prometheus-cli metrics --url http://localhost:9090 --csv metrics.csv
```

**Expected**: CSV file created with `name,type,help` columns. Stdout still shows tabular output plus `csv: metrics.csv` line.

### 5. Error — no URL

```bash
prometheus-cli metrics
```

**Expected**: Error about missing `--url`, exit code 2.

### 6. Error — unreachable server

```bash
prometheus-cli metrics --url http://localhost:99999
```

**Expected**: Connection error on stderr, exit code 1.

## Running Tests

```bash
make test        # unit tests
make check-all   # linting + formatting
```
