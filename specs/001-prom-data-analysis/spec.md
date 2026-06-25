# Feature Specification: Prometheus Data Analysis CLI

**Feature Branch**: `001-prom-data-analysis`

**Created**: 2026-06-25

**Status**: Draft

**Input**: User description: "CLI tool with three sub-commands for querying Prometheus/Thanos, analyzing exported data, and computing correlations between datasets — designed for AI agent consumption."

## Clarifications

### Session 2026-06-25

- Q: What CSV column layout for multi-series query results? → A: Wide format — one column per unique label combination (e.g., `timestamp, up{instance="web:9090"}, up{instance="db:9090"}, ...`).
- Q: What stdout output structure for AI agent consumption? → A: Key-value pairs, one per line (e.g., `min: 0.42`), grouped by series with indentation.
- Q: How does correlate handle multi-series CSV files? → A: Auto-pick first value column (first non-timestamp column) from each file. Optional `--column` flag to select a specific column.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Query Prometheus and Export Data (Priority: P1)

An AI agent needs to pull time-series data from a Prometheus or Thanos
endpoint for a specific PromQL query and time range. The agent wants
full-resolution data saved to CSV and/or a graph image for visual
inspection, plus a downsampled summary printed to stdout for quick
reasoning.

**Why this priority**: Core data acquisition — nothing else works
without data export.

**Independent Test**: Run the query sub-command against a Prometheus
endpoint with a known metric, verify CSV output matches expected
columns/rows, verify graph image is generated, verify stdout shows
downsampled summary.

**Acceptance Scenarios**:

1. **Given** a running Prometheus endpoint, **When** user runs
   `query --url http://prom:9090 --query 'up' --start 2026-06-25T00:00:00Z --end 2026-06-25T01:00:00Z --csv data.csv --graph graph.png`, **Then** CSV file contains timestamped metric values in wide format (one column per series) and graph image is created.

2. **Given** a PromQL query stored in `query.txt`, **When** user runs
   `query --url http://prom:9090 --query @query.txt --interval 1h`,
   **Then** tool reads query from file, fetches last 1 hour of data,
   prints downsampled summary to stdout as key-value pairs.

3. **Given** `--csv` and `--graph` are omitted, **When** user runs
   query sub-command, **Then** only downsampled summary prints to
   stdout as key-value pairs, no files created.

4. **Given** a query returning multiple time series (different label
   sets), **When** user runs query, **Then** all series are included
   in CSV as separate columns with label-based headers (wide format).

5. **Given** `--downsample 1h` is specified, **When** full data is
   fetched, **Then** stdout shows per-hour averages as key-value pairs
   while CSV/graph contain full-resolution data.

---

### User Story 2 - Analyze Exported CSV Data (Priority: P2)

An AI agent has a previously exported CSV file and wants statistical
analysis: downsampling, min, max, mean, median, standard deviation,
percentiles, and trend detection — all printed to stdout for reasoning.

**Why this priority**: Post-processing is essential for AI agents to
reason about data without re-querying Prometheus.

**Independent Test**: Given a known CSV file with predictable values,
run the analyze sub-command and verify statistical output matches
expected calculations.

**Acceptance Scenarios**:

1. **Given** a CSV file from the query sub-command, **When** user runs
   `analyze data.csv`, **Then** stdout shows min, max, mean, median,
   stdev, p95, p99, and sample count as key-value pairs for each
   series (one group per column).

2. **Given** `--downsample 1h` is specified, **When** user runs
   analyze, **Then** stdout shows per-hour aggregated statistics as
   key-value pairs.

3. **Given** a CSV with multiple series (multiple value columns),
   **When** user runs analyze, **Then** statistics are computed and
   displayed per column.

---

### User Story 3 - Correlate Two Datasets (Priority: P3)

An AI agent wants to determine whether two metrics are related (e.g.,
does CPU usage correlate with request latency?). The agent provides
two CSV files and gets correlation metrics.

**Why this priority**: Correlation analysis enables root-cause
reasoning but depends on working data export and analysis.

**Independent Test**: Given two CSV files with known linear
relationship, run correlate and verify correlation coefficient is
near 1.0. Given uncorrelated data, verify coefficient is near 0.

**Acceptance Scenarios**:

1. **Given** two CSV files with time-aligned data, **When** user runs
   `correlate file1.csv file2.csv`, **Then** tool auto-selects first
   value column from each file and stdout shows Pearson correlation
   coefficient and p-value as key-value pairs.

2. **Given** a multi-column CSV, **When** user runs
   `correlate file1.csv file2.csv --column cpu_usage`, **Then** tool
   uses the specified column from each file for correlation.

3. **Given** two datasets with potential time-lag relationship,
   **When** user runs correlate with lag detection enabled, **Then**
   tool reports optimal lag offset and correlation at that lag.

4. **Given** datasets with different time ranges or sampling rates,
   **When** user runs correlate, **Then** tool aligns and interpolates
   data before computing correlation, reporting any alignment issues.

---

### Edge Cases

- Query returns empty result set (no data for time range)
- Query returns error from Prometheus (invalid PromQL, unreachable)
- CSV file is malformed or missing expected columns
- Two CSV files have no overlapping time range for correlation
- Very large datasets (millions of data points)
- Network timeout during Prometheus query
- Time range specified with --interval but no --end (assume "now")
- Query file (@file.txt) does not exist or is empty
- Correlate called with --column that does not exist in CSV
- CSV has only a timestamp column and no value columns

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST connect to any Prometheus-compatible HTTP
  API endpoint (Prometheus, Thanos, VictoriaMetrics, Mimir). System
  MUST accept optional `--token` flag for bearer token auth. If
  omitted, system MUST attempt `oc whoami -t` for token. If both
  fail, system MUST proceed without auth header.
- **FR-002**: System MUST accept PromQL queries as direct strings or
  via file reference using `@filepath` syntax
- **FR-003**: System MUST support absolute time ranges (--start/--end
  with ISO 8601 timestamps) and relative intervals (--interval with
  duration like 1h, 24h, 7d)
- **FR-004**: System MUST export full-resolution query results to CSV
  in wide format (timestamp column plus one value column per unique
  label combination) when --csv is specified
- **FR-005**: System MUST generate a time-series graph image when
  --graph is specified
- **FR-006**: System MUST print downsampled summary to stdout as
  key-value pairs (one per line, grouped by series), configurable
  via --downsample duration parameter; when omitted, auto-select
  based on time range
- **FR-007**: System MUST compute and display statistical measures:
  min, max, mean, median, standard deviation, percentiles (p95, p99),
  and sample count — output as key-value pairs per series
- **FR-008**: System MUST compute Pearson correlation between two
  datasets with p-value
- **FR-009**: System MUST handle time alignment and interpolation
  when correlating datasets with different sampling rates
- **FR-010**: System MUST support cross-correlation with lag detection
  for identifying time-shifted relationships
- **FR-011**: System MUST output all results to stdout as key-value
  pairs (e.g., `min: 0.42`), one per line, grouped by series with
  series header line, suitable for AI agent consumption
- **FR-012**: System MUST handle multi-series query results in wide
  CSV format, using label-based column headers (e.g.,
  `metric{label="value"}`)
- **FR-013**: System MUST auto-select the first value column (first
  non-timestamp column) when correlating files; optional `--column`
  flag overrides selection

### Key Entities

- **Time Series**: A sequence of (timestamp, value) pairs with
  associated metric name and label set
- **Query Result**: Collection of time series returned by a PromQL
  range query, including metadata
- **Statistical Summary**: Computed aggregates (min, max, mean,
  median, stdev, percentiles) for a time series
- **Correlation Result**: Pearson coefficient, p-value, optimal lag
  offset, and confidence metrics for a pair of time series

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Users can fetch and export Prometheus data in under
  30 seconds for queries returning up to 100,000 data points
- **SC-002**: Statistical analysis of a 100,000-point dataset
  completes in under 5 seconds
- **SC-003**: Correlation computation for two 100,000-point datasets
  completes in under 10 seconds
- **SC-004**: AI agent can parse all stdout output without additional
  processing or format negotiation
- **SC-005**: Tool handles all Prometheus-compatible API endpoints
  without endpoint-specific configuration
- **SC-006**: Exported CSV files can be re-imported for analysis
  without data loss or format ambiguity

## Assumptions

- Users have network access to a Prometheus-compatible API endpoint
- Authentication via `--token` flag (bearer token) with automatic
  fallback to `oc whoami -t` subprocess. No-auth fallback for local
  Prometheus instances without authentication
- CSV format uses wide layout: timestamp column with ISO 8601 values,
  one value column per series with label-based header
- Default downsampling when not specified: auto-select based on time
  range (e.g., 5-minute averages for 24h range)
- Graph output format is PNG
- Relative intervals (--interval) compute from "now" backward unless
  --end is also specified
- Stdout output uses key-value pair format (one per line), grouped
  by series, designed for LLM consumption
- Cross-correlation lag detection uses a bounded search window
  (default: up to 25% of the shorter dataset's duration)
- Correlate auto-selects first non-timestamp column unless --column
  is specified
