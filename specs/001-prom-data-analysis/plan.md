# Implementation Plan: Prometheus Data Analysis CLI

**Branch**: `001-prom-data-analysis` | **Date**: 2026-06-25 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/001-prom-data-analysis/spec.md`

## Summary

CLI tool with three sub-commands (`query`, `analyze`, `correlate`) for
fetching Prometheus/Thanos time-series data, computing statistics on
exported CSV files, and measuring correlation between datasets. Designed
for AI agent consumption with key-value pair stdout output. Uses wide
CSV format, argparse sub-commands, and functional Python patterns with
minimal dependencies.

## Technical Context

**Language/Version**: Python 3.11+

**Primary Dependencies**:
- requests (Prometheus HTTP API client)
- matplotlib (PNG graph generation; brings numpy)
- argparse (CLI; stdlib)

**Storage**: Files only (CSV export, PNG graphs)

**Testing**: pytest, with uv for project/dependency management

**Target Platform**: Linux (primary), macOS (secondary)

**Project Type**: CLI application

**Performance Goals**: 100k data points fetched in <30s, analysis in
<5s, correlation in <10s (per SC-001/002/003)

**Constraints**: Minimal external dependencies (constitution V). No
scipy — Pearson + p-value computed with numpy + math stdlib.

**Scale/Scope**: Single-user CLI tool processing datasets up to
millions of data points

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Status | Notes |
|-----------|--------|-------|
| I. Testable Code | ✅ PASS | Side effects isolated to client.py (HTTP), auth.py (subprocess), csv_io.py (file I/O), graph.py (file I/O). Core logic in pure functions. |
| II. TDD | ✅ PASS | pytest specified. Tests written before implementation per workflow. |
| III. Python Best Practices | ✅ PASS | pyproject.toml via uv, ruff for linting, type hints on all public functions, src/prometheus_cli/ layout. |
| IV. Functional Programming | ✅ PASS | All computation modules (stats, downsample, correlate) are pure functions. Dataclasses for data containers. No OOP. |
| V. Minimal Dependencies | ✅ PASS | 2 external runtime deps: requests (HTTP), matplotlib (graphs+numpy). stdlib for everything else. No scipy. |

## Project Structure

### Documentation (this feature)

```text
specs/001-prom-data-analysis/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── cli-contract.md
└── tasks.md             # Created by /speckit-tasks
```

### Source Code (repository root)

```text
src/prometheus_cli/
├── __init__.py
├── __main__.py           # python -m prometheus_cli entry point
├── cli.py                # argparse setup, sub-command dispatch
├── client.py             # Prometheus HTTP range query client
├── auth.py               # --token / oc whoami -t fallback
├── query.py              # query sub-command orchestration
├── analyze.py            # analyze sub-command orchestration
├── correlate.py          # correlate sub-command orchestration
├── csv_io.py             # CSV read/write in wide format
├── stats.py              # min/max/mean/median/stdev/percentiles
├── downsample.py         # time-bucket averaging
├── correlation.py        # Pearson, cross-correlation with lag
├── graph.py              # matplotlib PNG generation
├── formatting.py         # key-value pair stdout formatter
└── types.py              # dataclasses (TimeSeries, QueryResult, etc.)

tests/
├── conftest.py           # shared fixtures (sample CSVs, mock data)
├── unit/
│   ├── test_stats.py
│   ├── test_downsample.py
│   ├── test_csv_io.py
│   ├── test_correlation.py
│   ├── test_formatting.py
│   ├── test_auth.py
│   └── test_types.py
└── integration/
    ├── test_query_cmd.py
    ├── test_analyze_cmd.py
    └── test_correlate_cmd.py

pyproject.toml
README.md
```

**Structure Decision**: Single project with `src/` layout per Python
best practices (constitution III). Package name `prometheus_cli`.
All computation in pure function modules; I/O isolated at boundaries.

## Complexity Tracking

No constitution violations. No complexity justifications needed.
