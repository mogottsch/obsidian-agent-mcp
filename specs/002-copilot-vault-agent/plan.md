# Implementation Plan: Copilot Vault Agent

**Branch**: `002-copilot-vault-agent` | **Date**: 2026-03-28 | **Spec**: `/home/moritz/dev/privat/obsidian-agent-mcp/specs/002-copilot-vault-agent/spec.md`
**Input**: Feature specification from `/specs/002-copilot-vault-agent/spec.md`

**Note**: This template is filled in by the `/speckit.plan` command. See `.specify/templates/plan-template.md` for the execution workflow.

## Summary

Build a Python MCP service that exposes session-oriented client operations while delegating vault
work to a GitHub Copilot SDK backed coding agent. The service will run the Copilot agent against a
single configured Obsidian vault as its working directory, persist resumable sessions, and report
actual vault changes from per-run before-and-after filesystem diffs rather than model text.

## Technical Context

**Language/Version**: Python 3.11+  
**Primary Dependencies**: MCP Python SDK, github-copilot-sdk, Pydantic v2, pydantic-settings, SQLAlchemy 2.x, aiosqlite, pytest, pytest-asyncio, pytest-cov, Ruff  
**Storage**: SQLite in WAL mode for session state, Copilot session identifiers, per-run change journals, and message history; one configured Obsidian vault on disk  
**Testing**: pytest with asyncio support, contract plus integration plus unit coverage, live-ish SDK integration coverage where feasible, and coverage gate >=90%  
**Target Platform**: Linux service process with local access to the vault and a working GitHub Copilot CLI authentication context  
**Project Type**: MCP backend service  
**Performance Goals**: Session list and detail responses return in under 1 second for normal datasets, backend failures surface quickly with a clear error result, and vault mutations remain atomic and auditable  
**Constraints**: Single configured vault only, GitHub Copilot SDK must remain the execution engine, the vault must be the Copilot working directory, protected internal paths must be blocked, overlapping writes for the same session must be rejected, all commands use `uv`, and all boundary data uses Pydantic models  
**Scale/Scope**: One service instance, one vault, hundreds of resumable sessions, one active write per session, recent-message windows only, no alternative agent backends in this feature scope

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- [x] Confirm implementation uses Python and all documented commands use `uv`
- [x] Confirm external, persisted, and configuration data use typed Pydantic models
- [x] Confirm explicit type hints cover public APIs and business-critical internals
- [x] Confirm tests are defined before implementation and coverage target is at least 90%
- [x] Confirm `uv run ruff check` and `uv run ruff format --check` are included in validation

## Project Structure

### Documentation (this feature)

```text
specs/002-copilot-vault-agent/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   ├── client-session-tools.md
│   └── client-session-tools.md
└── tasks.md
```

### Source Code (repository root)

```text
src/
└── obsidian_mcp/
    ├── app.py
    ├── config.py
    ├── mcp_server.py
    ├── models/
    │   ├── api.py
    │   ├── domain.py
    │   ├── persistence.py
    │   └── errors.py
    ├── repositories/
    │   ├── run_repository.py
    │   ├── session_repository.py
    │   └── message_repository.py
    ├── services/
    │   ├── copilot_service.py
    │   ├── message_service.py
    │   └── session_service.py
    ├── storage/
    │   └── db.py
    └── vault/
        ├── policy.py
        └── writer.py

tests/
├── contract/
├── integration/
└── unit/

pyproject.toml
```

**Structure Decision**: Keep one client-facing MCP server for public session APIs. Let the Copilot
SDK operate directly in the configured vault working directory, enforce protected-path rules via
Copilot permission handling, and derive deterministic change summaries from per-run filesystem
snapshot diffs.

## Complexity Tracking

No constitutional violations or justified exceptions are required at planning time.
