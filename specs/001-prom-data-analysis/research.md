# Research: Prometheus Data Analysis CLI

## R1: Prometheus Range Query API

**Decision**: Use `/api/v1/query_range` endpoint with `query`, `start`,
`end`, and `step` parameters.

**Rationale**: Standard Prometheus HTTP API, supported by all compatible
backends (Thanos, VictoriaMetrics, Mimir). The `step` parameter controls
resolution server-side. We set `step` to a small value (e.g., scrape
interval) to get full-resolution data for CSV/graph export. Downsampling
for stdout is done client-side on the full dataset.

**Response format**: JSON with `data.result[]` array. Each element has
`metric` (label dict) and `values` (array of [timestamp, string_value]
pairs).

**Alternatives considered**:
- `/api/v1/query` (instant query): Only returns single point per series,
  not suitable for time ranges.
- gRPC (Thanos StoreAPI): Non-standard, would add grpc dependency,
  violates minimal deps principle.

## R2: Auth via Bearer Token / oc whoami -t

**Decision**: Accept `--token` flag for bearer token. If omitted, run
`oc whoami -t` subprocess and use its stdout as token. If both fail
(no flag, oc not available), proceed without auth header (plain HTTP).

**Rationale**: OpenShift environments use bearer tokens for Thanos/
Prometheus access. `oc whoami -t` is the standard way to get current
token. Graceful fallback to no-auth supports local/dev Prometheus.

**Implementation**: `auth.py` module with pure function
`resolve_token(token_arg: str | None) -> str | None`. Subprocess call
isolated at boundary.

**Alternatives considered**:
- Require token always: Breaks local dev use case.
- Read from env var: Could add `PROMETHEUS_TOKEN` env var as additional
  source, but `oc whoami -t` covers the primary use case. Can add later.

## R3: Graph Generation with matplotlib

**Decision**: Use matplotlib for PNG generation. Minimal usage: create
figure, plot each series as a line, label axes, save to PNG, close.

**Rationale**: matplotlib is the de facto Python graphing library. No
lighter alternative produces publication-quality PNGs. Brings numpy
which we also use for correlation math.

**Implementation**: `graph.py` module. Single pure-ish function
`render_graph(series: list[TimeSeries], output_path: str) -> None`.
Side effect (file write) is at the boundary.

**Alternatives considered**:
- plotext: Terminal-only, no PNG export.
- plotly: Heavier, HTML-oriented, not suited for CLI PNG output.
- gnuplot subprocess: External binary dependency, harder to test.

## R4: Pearson Correlation Without scipy

**Decision**: Implement Pearson correlation coefficient and p-value
using numpy for array math + math.sqrt/math.lgamma for t-distribution.

**Rationale**: scipy is a massive dependency (~150MB). Pearson r is
a simple formula: `r = cov(x,y) / (std(x) * std(y))`. P-value uses
t-statistic `t = r * sqrt((n-2)/(1-r^2))` with Student's
t-distribution CDF. The incomplete beta function for t-distribution
CDF can be approximated or implemented with ~30 lines of code.

**Implementation**: `correlation.py` with:
- `pearson(x, y) -> tuple[float, float]` (coefficient, p-value)
- `cross_correlate(x, y, max_lag) -> list[tuple[int, float]]`
  (lag offsets with correlation at each lag)
- numpy.correlate for cross-correlation computation

**Alternatives considered**:
- scipy.stats.pearsonr: Adds ~150MB dependency for one function.
- Manual implementation without numpy: Possible but numpy already
  present via matplotlib, and vectorized ops are faster for 100k+
  points.

## R5: Downsampling Strategy

**Decision**: Client-side time-bucket averaging. Group data points
into fixed-width time buckets and compute mean per bucket.

**Auto-select heuristic** (when `--downsample` omitted):
- < 1 hour range → 1-minute buckets
- 1–6 hours → 5-minute buckets
- 6–24 hours → 15-minute buckets
- 1–7 days → 1-hour buckets
- 7+ days → 6-hour buckets

**Rationale**: Simple, predictable, produces readable stdout output.
Full data always preserved in CSV. Downsampled data is for stdout
summary only.

**Alternatives considered**:
- Prometheus `step` parameter: Controls server-side resolution but
  we want full data in CSV. Using large step would lose data.
- LTTB (Largest-Triangle-Three-Buckets): Better for graph
  downsampling but harder to explain in key-value output.

## R6: CSV Wide Format Implementation

**Decision**: Use stdlib `csv` module. First column is `timestamp`
(ISO 8601). Remaining columns are `metric{label1="v1",label2="v2"}`
strings built from Prometheus label dicts.

**Rationale**: stdlib csv handles quoting/escaping. Wide format chosen
per clarification session. Column headers built by sorting label keys
for deterministic ordering.

**Implementation**: `csv_io.py` with:
- `write_csv(result: QueryResult, path: str) -> None`
- `read_csv(path: str) -> QueryResult`
- Column header construction: `metric_name{sorted_labels}`

**Alternatives considered**:
- pandas: Massive dependency, violates minimal deps principle.
- polars: Same issue.
