# CLI Contract: prometheus-cli

## Global Options

| Flag | Type | Default | Description |
|------|------|---------|-------------|
| --token | string | None | Bearer token for Prometheus auth. If omitted, runs `oc whoami -t`. If both fail, no auth header. |

## Sub-command: query

Fetch time-series data from Prometheus and export.

```
prometheus-cli query --url URL --query QUERY [time options] [output options] [--downsample DURATION]
```

| Flag | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| --url | string | yes | — | Prometheus-compatible API base URL |
| --query | string | yes | — | PromQL query string or `@filepath` to read from file |
| --start | string | no | — | Range start (ISO 8601). Required unless --interval used. |
| --end | string | no | now | Range end (ISO 8601) |
| --interval | string | no | — | Relative duration (e.g., 1h, 24h, 7d). Computes start from end. Mutually exclusive with --start. |
| --step | string | no | auto | Prometheus query step (e.g., 15s, 1m). Auto-selects based on range if omitted. |
| --csv | string | no | — | Output CSV file path. If omitted, no CSV written. |
| --graph | string | no | — | Output PNG graph file path. If omitted, no graph written. |
| --downsample | string | no | auto | Downsample duration for stdout summary (e.g., 1h, 5m). Auto-selects if omitted. |

**Stdout** (always): Downsampled summary as key-value pairs.

```
series: up{instance="web:9090",job="webapp"}
  bucket: 2026-06-25T00:00:00Z - 2026-06-25T01:00:00Z
  mean: 0.95
  count: 60

series: up{instance="db:9090",job="database"}
  bucket: 2026-06-25T00:00:00Z - 2026-06-25T01:00:00Z
  mean: 0.83
  count: 60
```

**Stderr**: Progress/error messages.

**Exit codes**: 0 success, 1 query/network error, 2 argument error.

## Sub-command: analyze

Compute statistics on a previously exported CSV file.

```
prometheus-cli analyze FILE [--downsample DURATION]
```

| Flag | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| FILE | positional | yes | — | Path to CSV file (from query sub-command) |
| --downsample | string | no | — | If set, show per-bucket aggregated stats |

**Stdout**: Statistical summary as key-value pairs.

```
series: up{instance="web:9090",job="webapp"}
  count: 1440
  min: 0.00
  max: 1.00
  mean: 0.83
  median: 1.00
  stdev: 0.37
  p95: 1.00
  p99: 1.00
```

When `--downsample` is specified, stats are per time bucket:

```
series: up{instance="web:9090",job="webapp"}
  bucket: 2026-06-25T00:00:00Z - 2026-06-25T01:00:00Z
    count: 60
    min: 0.00
    max: 1.00
    mean: 0.95
    stdev: 0.22
```

**Exit codes**: 0 success, 1 file/parse error, 2 argument error.

## Sub-command: correlate

Compute correlation between two CSV datasets.

```
prometheus-cli correlate FILE1 FILE2 [--column NAME] [--lag]
```

| Flag | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| FILE1 | positional | yes | — | First CSV file |
| FILE2 | positional | yes | — | Second CSV file |
| --column | string | no | — | Column name to use from both files. Default: first non-timestamp column. |
| --lag | flag | no | false | Enable cross-correlation lag detection |

**Stdout**: Correlation results as key-value pairs.

```
series_a: up{instance="web:9090",job="webapp"}
series_b: node_cpu_seconds_total{mode="idle"}
n_points: 1440
coefficient: 0.847
p_value: 0.00001
```

With `--lag`:

```
series_a: up{instance="web:9090",job="webapp"}
series_b: node_cpu_seconds_total{mode="idle"}
n_points: 1440
coefficient: 0.847
p_value: 0.00001
lag_offset: 5
lag_seconds: 300.0
lag_coefficient: 0.923
```

**Alignment**: If time ranges differ, tool uses overlapping range.
If sampling rates differ, tool interpolates to common rate. Reports
alignment info to stderr.

**Exit codes**: 0 success, 1 file/parse/alignment error, 2 argument
error.
