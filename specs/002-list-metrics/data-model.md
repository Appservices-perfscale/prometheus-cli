# Data Model: List Metrics

## Entities

### MetricInfo

Represents a single Prometheus metric's metadata.

| Field | Description |
|-------|-------------|
| name  | Metric name (e.g. `http_requests_total`) |
| type  | Metric type: counter, gauge, histogram, summary, or unknown |
| help  | Human-readable description (HELP text) |

**Constraints**:
- `name` is unique (deduplication key)
- `type` is one of: counter, gauge, histogram, summary, unknown
- `help` may be empty string if no HELP text exists
- Immutable (frozen dataclass)

### Relationships

- `MetricInfo` has no relationships to other entities
- List of `MetricInfo` is the direct output of the metadata API call
- Sorted alphabetically by `name` before display

### Deduplication

Prometheus `/api/v1/metadata` may return multiple entries per metric name (one per scrape target). Dedup rule:
1. Group by metric name
2. Take first non-empty `help` text found
3. Take first non-empty `type` found
4. Result: one `MetricInfo` per unique metric name
