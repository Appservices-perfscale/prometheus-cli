# Feature Specification: List Metrics

**Feature Branch**: `002-list-metrics`

**Created**: 2026-06-30

**Status**: Draft

**Input**: User description: "I want to add a subcommand to list available metrics in Prometheus server alongside with their description (help text)."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - List all available metrics with descriptions (Priority: P1)

As a user investigating a Prometheus instance, I want to run a single command that shows me all available metric names and their help text so I can quickly discover what data is available without browsing the Prometheus UI.

**Why this priority**: Core value of the feature — without this, nothing else matters.

**Independent Test**: Can be fully tested by running `prometheus-cli metrics --url <URL>` and verifying that metric names and help text are printed to stdout.

**Acceptance Scenarios**:

1. **Given** a running Prometheus server with metrics, **When** I run `prometheus-cli metrics --url http://localhost:9090`, **Then** I see a list of all metric names with their HELP descriptions printed to stdout.
2. **Given** a running Prometheus server, **When** I run the metrics subcommand, **Then** the output includes metric name, type (counter/gauge/histogram/summary), and help text for each metric.

---

### User Story 2 - Filter metrics by name pattern (Priority: P2)

As a user looking for specific metrics, I want to filter the list by a substring or pattern so I can narrow down results when there are hundreds of metrics.

**Why this priority**: Prometheus instances often expose thousands of metrics. Filtering is essential for usability but not strictly required for MVP.

**Independent Test**: Can be tested by running `prometheus-cli metrics --url <URL> --filter "http"` and verifying only metrics containing "http" in their name appear.

**Acceptance Scenarios**:

1. **Given** a Prometheus server with many metrics, **When** I run `prometheus-cli metrics --url <URL> --filter "http_request"`, **Then** only metrics whose names contain "http_request" are displayed.
2. **Given** a filter that matches no metrics, **When** I run the command with that filter, **Then** I see an empty result with a message indicating no metrics matched.

---

### User Story 3 - Export metrics list to CSV (Priority: P3)

As a user who wants to document or analyze available metrics offline, I want to export the metrics list to a CSV file.

**Why this priority**: Consistent with existing CLI patterns (query subcommand supports --csv). Useful but not essential for discovery.

**Independent Test**: Can be tested by running `prometheus-cli metrics --url <URL> --csv metrics.csv` and verifying the CSV file contains metric name, type, and help columns.

**Acceptance Scenarios**:

1. **Given** a Prometheus server with metrics, **When** I run `prometheus-cli metrics --url <URL> --csv output.csv`, **Then** a CSV file is created with columns for metric name, type, and help text.

---

### Edge Cases

- What happens when the Prometheus server is unreachable? -> Display a clear connection error message and exit with non-zero status.
- What happens when authentication is required but no token is provided? -> Display an authentication error and hint about --token flag.
- What happens when the server returns an empty metrics list? -> Display a message indicating no metrics were found.
- What happens when a metric has no HELP text? -> Display the metric with an empty or "N/A" help field.
- What happens when a metric has no TYPE? -> Display the metric with type shown as "unknown".

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST provide a `metrics` subcommand that queries the Prometheus metadata API to retrieve all available metric names.
- **FR-002**: System MUST display each metric's name, type (counter, gauge, histogram, summary, unknown), and help text.
- **FR-003**: System MUST use the existing `--url` top-level argument for Prometheus server address.
- **FR-004**: System MUST use the existing `--token` top-level argument for authentication when needed.
- **FR-005**: System MUST support a `--filter` option to filter metrics by name substring (case-insensitive).
- **FR-006**: System MUST support a `--csv` option to export the metrics list to a CSV file.
- **FR-007**: System MUST display results sorted alphabetically by metric name.
- **FR-008**: System MUST display a clear error message when the Prometheus server is unreachable or returns an error.
- **FR-009**: System MUST exit with non-zero status code on errors.
- **FR-010**: System MUST print a human-readable tabular format to stdout by default, consistent with existing `query` subcommand output style.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Users can discover all available metrics on a Prometheus instance with a single command invocation.
- **SC-002**: Users can find a specific metric by name within seconds using the filter option, even on instances with thousands of metrics.
- **SC-003**: Output is immediately understandable without referring to documentation — metric name, type, and purpose are visible at a glance.
- **SC-004**: The subcommand follows the same patterns as existing subcommands (query, analyze, correlate), requiring no additional learning for existing users.

## Assumptions

- The Prometheus server exposes the standard `/api/v1/metadata` endpoint (available in Prometheus 2.4+).
- The `--url` and `--token` top-level arguments already exist and are reusable by the new subcommand.
- The tabular stdout format follows the same style established by the existing `query` subcommand.
- The `--filter` option uses simple case-insensitive substring matching (not regex) as a reasonable default.
- Metrics metadata may include duplicate entries (same metric from multiple targets); the system deduplicates by metric name, preferring the first non-empty help text found.
