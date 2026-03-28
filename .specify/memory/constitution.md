<!--
Sync Impact Report
Version change: template -> 1.0.0
Modified principles:
- Placeholder principle 1 -> I. Python First
- Placeholder principle 2 -> II. Typed Pydantic Boundaries
- Placeholder principle 3 -> III. Tests Prove Behavior
- Placeholder principle 4 -> IV. Ruff Enforces Quality
- Placeholder principle 5 -> V. Small, Safe, Observable Changes
Added sections:
- Engineering Standards
- Delivery Workflow
Removed sections:
- None
Templates requiring updates:
- ✅ updated `.specify/templates/plan-template.md`
- ✅ updated `.specify/templates/spec-template.md`
- ✅ updated `.specify/templates/tasks-template.md`
- ✅ updated `.opencode/command/speckit.tasks.md`
- ✅ updated `.opencode/command/speckit.implement.md`
Follow-up TODOs:
- None
-->
# Obsidian Agent MCP Constitution

## Core Principles

### I. Python First
All application and automation code MUST target Python 3.11+ unless an approved plan records a
specific exception. Dependency management, environment creation, lockfile updates, and documented
run commands MUST use `uv`. New setup instructions MUST show `uv` commands, not mixed package or
virtualenv tooling. Rationale: one language and one toolchain keep development, packaging, and
operations consistent.

### II. Typed Pydantic Boundaries
All request bodies, response payloads, persisted records, configuration objects, and internal
message shapes MUST be represented with Pydantic models. Production Python code MUST use explicit
type hints on public functions, methods, class attributes, and business-critical internal helpers.
`Any`, ad hoc dictionaries, and untyped pass-through data are prohibited except at a third-party
boundary that is converted to a typed Pydantic model immediately. Rationale: strict schemas and
typing make contracts reviewable and failures obvious.

### III. Tests Prove Behavior
Every behavior change MUST be accompanied by tests that fail before the implementation is accepted.
Unit tests MUST cover local logic, and integration or contract tests MUST cover API, persistence,
agent, and filesystem boundaries whenever those areas change. Merged work MUST keep application
coverage at or above 90 percent and MUST not reduce coverage for touched modules. Rationale:
strong coverage is required to protect session continuity and vault safety.

### IV. Ruff Enforces Quality
`uv run ruff check` and `uv run ruff format --check` MUST pass before review is complete or code
is merged. Ruff is the default enforcement point for linting, import sorting, and formatting, and
new Python contributions MUST fit within that workflow. Rule suppressions MUST be rare and
documented in the relevant planning or review artifact. Rationale: one fast quality gate keeps the
entire repository aligned without fragmented tooling.

### V. Small, Safe, Observable Changes
Implementations MUST prefer simple designs, narrow file mutations, typed error paths, and explicit
logging around agent calls, persistence operations, and vault writes. Plans and tasks MUST call out
write-safety constraints, change tracking, and operational visibility for every feature that can
mutate user data. Rationale: this project succeeds only if note edits are safe, auditable, and
easy to reason about.

## Engineering Standards

- Repository plans MUST assume a Python project rooted in `src/` and `tests/`, with dependencies
  and tool configuration declared in `pyproject.toml`.
- Validation, serialization, settings, and persistence-facing records MUST use Pydantic models
  instead of loose dictionaries or tuples.
- Test tooling MUST include `pytest` and coverage reporting, and quality tooling MUST include Ruff.
- Runtime and contributor documentation MUST describe execution commands with `uv run ...`.
- Any exception to these standards MUST be justified in the active implementation plan's
  complexity or exception tracking section.

## Delivery Workflow

- Every specification MUST define independently testable user scenarios, measurable success
  criteria, validation rules for external data, and relevant edge cases.
- Every implementation plan MUST pass a constitution check that confirms Python usage, `uv`
  workflow, typed Pydantic models, explicit typing expectations, required test strategy, coverage
  target, and Ruff validation commands.
- Every task list MUST include setup for `uv`, Ruff, pytest, and coverage reporting, plus test
  tasks before implementation tasks for each user story.
- Before work is considered complete, the project MUST pass `uv run ruff check`,
  `uv run ruff format --check`, and the repository test command with coverage enabled.

## Governance

This constitution overrides conflicting guidance in local plans, task lists, command prompts, and
supporting documentation.

Amendments MUST be made through an explicit update to `.specify/memory/constitution.md` and MUST
include the same change set's template and command sync work when affected artifacts exist.

Versioning follows semantic versioning for governance changes: MAJOR for incompatible principle
redefinitions or removals, MINOR for new principles or materially expanded obligations, and PATCH
for clarifications that do not change enforcement.

Compliance review is mandatory in every plan, task list, and implementation review. Any temporary
exception MUST identify the violated principle, justify the exception, name the containment plan,
and create follow-up work to remove the exception.

**Version**: 1.0.0 | **Ratified**: 2026-03-28 | **Last Amended**: 2026-03-28
