# Tasks: List Metrics

**Input**: Design documents from `specs/002-list-metrics/`

**Prerequisites**: plan.md (required), spec.md (required), research.md, data-model.md, contracts/cli-contract.md

**Tests**: Included — constitution mandates TDD (Red-Green-Refactor).

**Organization**: Tasks grouped by user story for independent implementation and testing.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)

---

## Phase 1: Setup

**Purpose**: Shared data type needed by all stories

- [x] T001 Add MetricInfo frozen dataclass to src/prometheus_cli/types.py
- [x] T002 Add unit tests for MetricInfo in tests/unit/test_types.py

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Client and CLI wiring that MUST be complete before any user story

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [x] T003 Write unit tests for fetch_metadata() in tests/unit/test_client.py (RED phase — tests must fail)
- [x] T004 Implement fetch_metadata() in src/prometheus_cli/client.py — call /api/v1/metadata, parse response, dedup by metric name, return list[MetricInfo] sorted alphabetically
- [x] T005 Add _add_metrics_parser() to src/prometheus_cli/cli.py — register `metrics` subcommand with --filter and --csv arguments
- [x] T006 Wire `metrics` command in main() dispatch in src/prometheus_cli/cli.py

**Checkpoint**: Foundation ready — `prometheus-cli metrics --help` works, fetch_metadata() tested

---

## Phase 3: User Story 1 — List all metrics with descriptions (Priority: P1) 🎯 MVP

**Goal**: `prometheus-cli metrics --url <URL>` shows all metric names, types, and help text in tabular format

**Independent Test**: Run command against any Prometheus instance, verify tabular output with name/type/help columns

### Tests for User Story 1

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [x] T007 [P] [US1] Write unit tests for format_metrics_output() in tests/unit/test_formatting.py — test header lines (url, total), tabular output, empty list case
- [x] T008 [P] [US1] Write orchestration tests for run_metrics() in tests/unit/test_metrics_orchestration.py — test success path, connection error handling, missing --url error

### Implementation for User Story 1

- [x] T009 [US1] Implement format_metrics_output() in src/prometheus_cli/formatting.py — header with url + total count, pipe-separated table with name/type/help columns
- [x] T010 [US1] Create src/prometheus_cli/metrics.py with run_metrics() — orchestrate: resolve token, fetch metadata, format output, print. Handle errors with stderr + sys.exit(1)
- [x] T011 [US1] Verify all tests pass: `make test && make check-all`

**Checkpoint**: US1 complete — `prometheus-cli metrics --url <URL>` shows full metrics table

---

## Phase 4: User Story 2 — Filter metrics by name pattern (Priority: P2)

**Goal**: `--filter` option filters metrics by case-insensitive substring match

**Independent Test**: Run with `--filter "http"`, verify only matching metrics shown

### Tests for User Story 2

- [x] T012 [P] [US2] Add filter tests to tests/unit/test_formatting.py — filtered output shows correct total, header includes filter value
- [x] T013 [P] [US2] Add filter tests to tests/unit/test_metrics_orchestration.py — verify filtering logic, empty filter result message

### Implementation for User Story 2

- [x] T014 [US2] Add filtering logic to run_metrics() in src/prometheus_cli/metrics.py — case-insensitive substring match on metric name, pass filter string to formatter
- [x] T015 [US2] Update format_metrics_output() in src/prometheus_cli/formatting.py — show `filter:` in header, show "No metrics found matching..." message when empty after filter
- [x] T016 [US2] Verify all tests pass: `make test && make check-all`

**Checkpoint**: US2 complete — `--filter` narrows results, shows "no matches" message when appropriate

---

## Phase 5: User Story 3 — Export metrics list to CSV (Priority: P3)

**Goal**: `--csv` option writes metric name, type, help to CSV file

**Independent Test**: Run with `--csv metrics.csv`, verify CSV file has correct columns and data

### Tests for User Story 3

- [x] T017 [P] [US3] Write CSV export tests in tests/unit/test_metrics_orchestration.py — verify CSV file created with name/type/help columns, verify stdout shows csv path

### Implementation for User Story 3

- [x] T018 [US3] Add write_metrics_csv() function to src/prometheus_cli/metrics.py — write name,type,help columns using csv.writer
- [x] T019 [US3] Wire CSV export in run_metrics() in src/prometheus_cli/metrics.py — call write_metrics_csv() when --csv provided, append csv path to formatter
- [x] T020 [US3] Update format_metrics_output() in src/prometheus_cli/formatting.py — append `csv: <path>` line when csv_path provided
- [x] T021 [US3] Verify all tests pass: `make test && make check-all`

**Checkpoint**: All user stories independently functional

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Final validation across all stories

- [x] T022 Run full quickstart.md validation scenarios against a live Prometheus instance
- [x] T023 Run `make test && make check-all` — final pass

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies — start immediately
- **Foundational (Phase 2)**: Depends on Phase 1 (needs MetricInfo type)
- **US1 (Phase 3)**: Depends on Phase 2 (needs fetch_metadata, CLI wiring)
- **US2 (Phase 4)**: Depends on Phase 3 (extends run_metrics + formatter)
- **US3 (Phase 5)**: Depends on Phase 3 (extends run_metrics + formatter). Can parallel with US2.
- **Polish (Phase 6)**: Depends on all desired stories complete

### Within Each User Story

- Tests MUST be written and FAIL before implementation (TDD — constitution mandate)
- Tests marked [P] can run in parallel within a story
- Implementation tasks are sequential within a story

### Parallel Opportunities

- T007 + T008 can run in parallel (different files)
- T012 + T013 can run in parallel (different files)
- US2 and US3 can run in parallel after US1 is complete (if extending independently)

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup (T001-T002)
2. Complete Phase 2: Foundational (T003-T006)
3. Complete Phase 3: User Story 1 (T007-T011)
4. **STOP and VALIDATE**: Test against live Prometheus instance
5. Ship if ready

### Incremental Delivery

1. Setup + Foundational -> Foundation ready
2. Add US1 -> Test independently -> Ship (MVP!)
3. Add US2 -> Test independently -> Ship
4. Add US3 -> Test independently -> Ship
5. Each story adds value without breaking previous stories

---

## Notes

- TDD is mandatory per constitution — every task that implements logic must have failing tests first
- [P] tasks = different files, no dependencies
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
