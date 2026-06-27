# Tasks: Prometheus Data Analysis CLI

**Input**: Design documents from `specs/001-prom-data-analysis/`

**Prerequisites**: plan.md (required), spec.md (required), research.md, data-model.md, contracts/cli-contract.md, quickstart.md

**Tests**: Included — constitution II (TDD) is NON-NEGOTIABLE. Red-Green-Refactor enforced.

**Organization**: Tasks grouped by user story for independent implementation and testing.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story (US1, US2, US3)
- Exact file paths included per plan.md project structure

---

## Phase 1: Setup

**Purpose**: Project initialization and tooling

- [x] T001 Create directory structure: `src/prometheus_cli/`, `tests/unit/`, `tests/integration/`
- [x] T002 Initialize uv project with pyproject.toml: deps requests, matplotlib; dev-deps pytest, ruff, mypy
- [x] T003 [P] Configure ruff and mypy settings in pyproject.toml
- [x] T004 [P] Create README.md with project name, one-line description, install/usage commands per quickstart.md

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Shared modules all sub-commands depend on. MUST complete before any user story.

**⚠️ CRITICAL**: No user story work can begin until this phase is complete.

### Tests (RED phase)

- [x] T005 Implement dataclasses in src/prometheus_cli/types.py per data-model.md (TimeSeries, QueryResult, StatsSummary, CorrelationResult, DownsampledPoint with validation)
- [x] T006 Write tests for types validation in tests/unit/test_types.py (field constraints, identity, column header generation)
- [x] T007 Create shared test fixtures in tests/conftest.py (sample TimeSeries, QueryResult, sample CSV strings, mock Prometheus JSON response)
- [x] T008 [P] Write tests for key-value formatting in tests/unit/test_formatting.py (single series, multi-series, downsampled buckets, stats summary, correlation result per cli-contract.md stdout examples)
- [x] T009 [P] Write tests for CSV wide-format read/write in tests/unit/test_csv_io.py (single series, multi-series, round-trip, label-based headers, malformed input)
- [x] T010 [P] Write tests for auth token resolution in tests/unit/test_auth.py (explicit token, oc subprocess success, oc not found, oc failure → None)

### Implementation (GREEN phase)

- [x] T011 [P] Implement formatting module in src/prometheus_cli/formatting.py (make T008 pass)
- [x] T012 [P] Implement CSV I/O module in src/prometheus_cli/csv_io.py (make T009 pass)
- [x] T013 [P] Implement auth module in src/prometheus_cli/auth.py (make T010 pass)
- [x] T014 Create CLI skeleton with argparse sub-commands in src/prometheus_cli/cli.py and entry points in src/prometheus_cli/__init__.py, src/prometheus_cli/__main__.py per cli-contract.md (global --token, query/analyze/correlate sub-commands with all flags)

**Checkpoint**: `uv run pytest tests/unit/` passes. `uv run prometheus-cli --help` shows sub-commands.

---

## Phase 3: User Story 1 - Query Prometheus and Export Data (Priority: P1) 🎯 MVP

**Goal**: Fetch time-series data from Prometheus, export CSV/graph, print downsampled summary.

**Independent Test**: Run query against mock/real Prometheus, verify CSV + graph + stdout output.

### Tests (RED phase)

- [x] T015 [P] [US1] Write tests for downsample in tests/unit/test_downsample.py (time-bucket averaging, auto-select heuristic per research.md R5, empty input, single point)
- [x] T016 [P] [US1] Write tests for Prometheus HTTP client in tests/unit/test_client.py (mock requests: successful range query, parse JSON response to QueryResult, @file query loading, network error, empty result, invalid PromQL response)
- [x] T017 [P] [US1] Write tests for graph generation in tests/unit/test_graph.py (PNG file created, multi-series plot, empty series handling)

### Implementation (GREEN phase)

- [x] T018 [P] [US1] Implement downsample module in src/prometheus_cli/downsample.py (make T015 pass)
- [x] T019 [P] [US1] Implement Prometheus client in src/prometheus_cli/client.py (make T016 pass)
- [x] T020 [US1] Implement graph module in src/prometheus_cli/graph.py (make T017 pass)

### Integration

- [x] T021 [US1] Write integration test for query sub-command in tests/integration/test_query_cmd.py (test CLI invocation with mock HTTP: CSV output, graph output, stdout-only mode, --downsample flag, --interval parsing, @file query, error exit codes per cli-contract.md)
- [x] T022 [US1] Implement query orchestration in src/prometheus_cli/query.py (wire client → csv_io → graph → downsample → formatting; make T021 pass)
- [x] T023 [US1] Wire query sub-command handler into src/prometheus_cli/cli.py

**Checkpoint**: `uv run pytest` passes. `uv run prometheus-cli query --help` works. Manual test per quickstart.md scenario 1 if Prometheus available.

---

## Phase 4: User Story 2 - Analyze Exported CSV Data (Priority: P2)

**Goal**: Compute min/max/mean/median/stdev/p95/p99 on CSV file, with optional downsampling.

**Independent Test**: Given known CSV, verify statistical output matches expected values.

### Tests (RED phase)

- [x] T024 [P] [US2] Write tests for statistics computation in tests/unit/test_stats.py (min/max/mean/median/stdev/p95/p99/count for known datasets, empty series, single value, all-same values)

### Implementation (GREEN phase)

- [x] T025 [US2] Implement stats module in src/prometheus_cli/stats.py (make T024 pass)

### Integration

- [x] T026 [US2] Write integration test for analyze sub-command in tests/integration/test_analyze_cmd.py (test CLI: basic stats output, --downsample bucketed stats, multi-column CSV, malformed CSV error, key-value output format per cli-contract.md)
- [x] T027 [US2] Implement analyze orchestration in src/prometheus_cli/analyze.py (wire csv_io → stats → downsample → formatting; make T026 pass)
- [x] T028 [US2] Wire analyze sub-command handler into src/prometheus_cli/cli.py

**Checkpoint**: `uv run pytest` passes. Manual test per quickstart.md scenario 2.

---

## Phase 5: User Story 3 - Correlate Two Datasets (Priority: P3)

**Goal**: Compute Pearson correlation and cross-correlation with lag detection between two CSV files.

**Independent Test**: Given two CSVs with known relationship, verify coefficient ≈ expected value.

### Tests (RED phase)

- [x] T029 [P] [US3] Write tests for Pearson correlation in tests/unit/test_correlation.py (perfect positive r=1.0, perfect negative r=-1.0, uncorrelated r≈0, p-value check, insufficient points error)
- [x] T030 [P] [US3] Write tests for cross-correlation with lag in tests/unit/test_correlation.py (known lag offset, no lag, max_lag boundary, time alignment and interpolation)

### Implementation (GREEN phase)

- [x] T031 [US3] Implement correlation module in src/prometheus_cli/correlation.py: pearson() and cross_correlate() functions using numpy (make T029, T030 pass)

### Integration

- [x] T032 [US3] Write integration test for correlate sub-command in tests/integration/test_correlate_cmd.py (test CLI: basic correlation, --column flag, --lag flag, mismatched time ranges, no overlap error, key-value output per cli-contract.md)
- [x] T033 [US3] Implement correlate orchestration in src/prometheus_cli/correlate.py (wire csv_io → correlation → formatting; make T032 pass)
- [x] T034 [US3] Wire correlate sub-command handler into src/prometheus_cli/cli.py

**Checkpoint**: `uv run pytest` passes. Manual test per quickstart.md scenario 3.

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Final quality pass across all user stories.

- [x] T035 [P] Run ruff check and fix all linting issues across src/ and tests/
- [x] T036 [P] Run mypy and fix all type annotation issues across src/
- [x] T037 Run full test suite (`uv run pytest -v`) and fix any failures
- [x] T038 Run quickstart.md full validation (all 4 scenarios)

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies — start immediately
- **Foundational (Phase 2)**: Depends on Setup — BLOCKS all user stories
- **US1 Query (Phase 3)**: Depends on Foundational
- **US2 Analyze (Phase 4)**: Depends on Foundational (independent of US1)
- **US3 Correlate (Phase 5)**: Depends on Foundational (independent of US1/US2)
- **Polish (Phase 6)**: Depends on all user stories complete

### Within Each User Story (TDD Cycle)

1. Write unit tests → verify they FAIL (RED)
2. Implement modules → verify tests PASS (GREEN)
3. Write integration test → verify it FAILS (RED)
4. Implement orchestration → verify integration test PASSES (GREEN)
5. Wire into CLI
6. Checkpoint validation

### Parallel Opportunities

```text
# Phase 2 — tests can be written in parallel:
T008, T009, T010 (formatting, csv_io, auth tests)
# Then implementations in parallel:
T011, T012, T013 (formatting, csv_io, auth impl)

# Phase 3 — US1 tests in parallel:
T015, T016, T017 (downsample, client, graph tests)
# Then US1 implementations in parallel:
T018, T019 (downsample, client impl)

# Phase 5 — US3 tests in parallel:
T029, T030 (pearson, cross-correlation tests)

# User stories can run in parallel after Phase 2:
Phase 3 (US1) || Phase 4 (US2) || Phase 5 (US3)
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL — blocks all stories)
3. Complete Phase 3: User Story 1 (query)
4. **STOP and VALIDATE**: Test query sub-command independently
5. Functional CLI that fetches Prometheus data

### Incremental Delivery

1. Setup + Foundational → Foundation ready
2. Add US1 Query → Test → MVP!
3. Add US2 Analyze → Test → CSV analysis works
4. Add US3 Correlate → Test → Full feature set
5. Polish → Production ready

---

## Notes

- [P] tasks = different files, no dependencies
- TDD enforced: tests written and FAIL before implementation
- Each user story independently testable at its checkpoint
- Commit after each task or logical group
- All stdout output follows key-value format per cli-contract.md
