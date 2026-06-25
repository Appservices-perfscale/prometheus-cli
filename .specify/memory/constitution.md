<!--
  Sync Impact Report
  Version change: 0.0.0 → 1.0.0 (MAJOR: initial ratification)
  Modified principles: N/A (all new)
  Added sections:
    - I. Testable Code
    - II. Test-Driven Development
    - III. Python Best Practices
    - IV. Functional Programming
    - V. Minimal Dependencies
    - Governance
  Removed sections: None
  Templates requiring updates:
    - .specify/templates/plan-template.md ✅ no changes needed (generic)
    - .specify/templates/spec-template.md ✅ no changes needed (generic)
    - .specify/templates/tasks-template.md ✅ aligned (TDD flow present)
    - .specify/templates/checklist-template.md ✅ no changes needed (generic)
  Follow-up TODOs: None
-->

# Prometheus CLI Constitution

## Core Principles

### I. Testable Code

All code MUST be written for testability. Every module, function, and
component MUST be independently testable in isolation. Side effects
MUST be pushed to boundaries (entry points, I/O adapters) so core
logic remains pure and deterministic. No function may combine business
logic with I/O without explicit justification.

### II. Test-Driven Development (NON-NEGOTIABLE)

TDD is mandatory for all feature work:
- Tests MUST be written before implementation
- Tests MUST fail before implementation begins (Red phase)
- Implementation MUST make tests pass with minimal code (Green phase)
- Refactoring MUST NOT change external behavior (Refactor phase)
- Red-Green-Refactor cycle is strictly enforced
- No implementation PR may be merged without corresponding tests

### III. Python Best Practices

Follow established Python community standards:
- Project MUST use standard Python tooling (pyproject.toml, virtual
  environments, pip/uv)
- Code MUST conform to PEP 8 style, enforced via linter (ruff)
- Type hints MUST be used on all public function signatures
- Project MUST use conventional directory layout:
  `src/<package>/` for source, `tests/` for tests
- Dependencies MUST be pinned with lock files for reproducibility
- Code MUST target Python 3.11+ unless constraints require otherwise

### IV. Functional Programming Patterns

Prefer functional patterns over object-oriented design:
- Pure functions preferred: same input -> same output, no side effects
- Data transformations via map/filter/reduce pipelines preferred over
  mutable loops
- Immutable data structures preferred; avoid in-place mutation
- Composition over inheritance; combine small functions into larger
  workflows
- State MUST be explicit and passed as arguments, not hidden in
  class instances or globals
- Classes permitted only for data containers (dataclasses/NamedTuple)
  and framework-required interfaces

### V. Minimal Dependencies

External dependencies MUST be justified and minimized:
- Standard library MUST be preferred over third-party packages
- Each external dependency MUST solve a problem that would require
  significant effort to implement correctly in-house
- No transitive dependency bloat: prefer packages with few or zero
  sub-dependencies
- Dependencies MUST be audited for maintenance status and security
- Dev dependencies (testing, linting) are exempt from minimization
  but MUST still be justified

## Development Workflow

- All feature work follows TDD cycle (Principle II)
- Branches per feature, merged via PR with passing tests
- Linting and type checking MUST pass before merge
- Code review MUST verify adherence to all five principles

## Governance

This constitution supersedes all other development practices for the
Prometheus CLI project. Amendments require:
- Written proposal documenting the change
- Justification for why existing principles are insufficient
- Migration plan for existing code if principles change
- Version bump following semantic versioning (MAJOR for principle
  removal/redefinition, MINOR for additions, PATCH for clarifications)

All PRs and code reviews MUST verify compliance with these principles.
Complexity MUST be justified against the Minimal Dependencies and
Functional Programming principles.

**Version**: 1.0.0 | **Ratified**: 2026-06-25 | **Last Amended**: 2026-06-25
