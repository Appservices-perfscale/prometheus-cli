# Data Model: Prometheus Data Analysis CLI

All types are Python dataclasses (per constitution IV — classes only
for data containers).

## TimeSeries

A single metric series with timestamps and values.

| Field | Type | Description |
|-------|------|-------------|
| metric_name | str | Prometheus metric name (e.g., `up`) |
| labels | dict[str, str] | Label key-value pairs (e.g., `{"instance": "web:9090"}`) |
| timestamps | list[float] | Unix epoch timestamps |
| values | list[float] | Corresponding metric values |

**Identity**: Unique by (metric_name, frozenset(labels.items())).

**Column header**: `metric_name{key1="v1",key2="v2"}` with keys sorted
alphabetically. If no labels: just `metric_name`.

## QueryResult

Collection of time series from a single Prometheus range query.

| Field | Type | Description |
|-------|------|-------------|
| query | str | Original PromQL query string |
| start | float | Range start (Unix epoch) |
| end | float | Range end (Unix epoch) |
| step | float | Query step in seconds |
| series | list[TimeSeries] | Result time series |

## StatsSummary

Statistical summary for one time series or column.

| Field | Type | Description |
|-------|------|-------------|
| series_name | str | Column header or series identifier |
| count | int | Number of data points |
| min | float | Minimum value |
| max | float | Maximum value |
| mean | float | Arithmetic mean |
| median | float | Median (p50) |
| stdev | float | Standard deviation (population) |
| p95 | float | 95th percentile |
| p99 | float | 99th percentile |

## CorrelationResult

Result of Pearson correlation between two series.

| Field | Type | Description |
|-------|------|-------------|
| series_a | str | First series/column name |
| series_b | str | Second series/column name |
| coefficient | float | Pearson r (-1.0 to 1.0) |
| p_value | float | Statistical significance |
| n_points | int | Number of aligned data points used |
| lag_offset | int or None | Optimal lag (data points) if lag detection used |
| lag_seconds | float or None | Optimal lag in seconds if lag detection used |
| lag_coefficient | float or None | Pearson r at optimal lag |

## DownsampledPoint

Single point in a downsampled summary.

| Field | Type | Description |
|-------|------|-------------|
| bucket_start | float | Bucket start timestamp (Unix epoch) |
| bucket_end | float | Bucket end timestamp (Unix epoch) |
| mean | float | Mean value in bucket |
| count | int | Number of raw points in bucket |

## Relationships

```text
QueryResult 1──* TimeSeries
TimeSeries  1──* DownsampledPoint  (computed, not stored)
TimeSeries  1──1 StatsSummary      (computed, not stored)
(TimeSeries, TimeSeries) ──1 CorrelationResult (computed)
```

## Validation Rules

- TimeSeries: len(timestamps) == len(values)
- TimeSeries: timestamps must be monotonically non-decreasing
- QueryResult: start <= end
- QueryResult: step > 0
- StatsSummary: count > 0
- CorrelationResult: -1.0 <= coefficient <= 1.0
- CorrelationResult: 0.0 <= p_value <= 1.0
