# Research: List Metrics

## R1: Prometheus Metadata API

**Decision**: Use `/api/v1/metadata` endpoint.

**Rationale**: Standard Prometheus API (available since 2.4) returns all metric names with type and help text in a single call. Response format:
```json
{
  "status": "success",
  "data": {
    "<metric_name>": [
      {
        "type": "counter",
        "help": "Total number of HTTP requests.",
        "unit": ""
      }
    ]
  }
}
```
Each metric name maps to a list of metadata entries (one per scrape target exposing that metric). Dedup by taking first non-empty help/type.

**Alternatives considered**:
- `/api/v1/label/__name__/values` — returns names only, no help/type. Would need additional calls per metric.
- `/api/v1/targets/metadata` — per-target, more complex, same data.

## R2: HTTP Client Pattern

**Decision**: Reuse existing `requests`-based pattern from `client.py`.

**Rationale**: `fetch_range()` already handles URL construction, bearer token auth, timeout, and `raise_for_status()`. New `fetch_metadata()` follows same pattern: build URL, set headers, GET, parse JSON.

**Alternatives considered**: None — consistency with existing code is the right call.

## R3: Output Format

**Decision**: Tabular stdout format consistent with `format_query_output()`.

**Rationale**: Existing query output uses `key: value` header lines + pipe-separated table. Metrics output follows same pattern:
```
url: http://localhost:9090
filter: http (if applied)
total: 42

name                          | type      | help
go_gc_duration_seconds        | summary   | A summary of the GC invocation durations.
http_requests_total           | counter   | Total number of HTTP requests.
```

**Alternatives considered**: JSON output — too verbose for discovery use case, can add later.

## R4: CSV Export Pattern

**Decision**: Reuse `csv` stdlib writer pattern from `csv_io.py`.

**Rationale**: Existing `write_csv()` uses stdlib `csv.writer`. New metrics CSV export follows same pattern with columns: `name`, `type`, `help`.

**Alternatives considered**: None — stdlib csv is already the project pattern.
