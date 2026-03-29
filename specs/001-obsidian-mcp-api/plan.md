# Implementation Plan: Obsidian MCP Session API

**Branch**: `001-obsidian-mcp-api` | **Date**: 2026-03-28 | **Spec**: `/home/moritz/dev/privat/obsidian-agent-mcp/specs/001-obsidian-mcp-api/spec.md`
**Input**: Feature specification from `/specs/001-obsidian-mcp-api/spec.md`

**Note**: This template is filled in by the `/speckit.plan` command. See `.specify/templates/plan-template.md` for the execution workflow.

## Summary

Build a container-ready Python MCP service that exposes `send_message`, `list_sessions`, and
`get_session`, persists long-lived sessions in SQLite, and applies safe note changes to one
configured Obsidian vault with protected-path enforcement, atomic writes, and reject-and-retry
concurrency handling for overlapping writes on the same session.

## Technical Context

**Language/Version**: Python 3.11+  
**Primary Dependencies**: MCP Python SDK, github-copilot-sdk, Pydantic v2, pydantic-settings, SQLAlchemy 2.x, aiosqlite, pytest, pytest-asyncio, pytest-cov, Ruff  
**Storage**: SQLite in WAL mode for session state and change summaries, plus the configured Obsidian vault on disk  
**Testing**: pytest with pytest-asyncio and pytest-cov, contract plus integration plus unit coverage, coverage gate >=90%  
**Target Platform**: Linux service process with mounted vault and data volumes  
**Project Type**: MCP backend service  
**Performance Goals**: `list_sessions` and `get_session` return in under 1 second for normal datasets, successful `send_message` requests complete within 5 seconds when no extended assistant processing is required, and note writes remain atomic and user-perceived as responsive  
**Constraints**: Single configured vault only, reject overlapping writes for the same session, block `.obsidian/` and sync internals, apply atomic writes, use `uv` for all commands, use typed Pydantic models at every boundary  
**Scale/Scope**: One service instance, one vault, hundreds of concurrent stored sessions, one active write per session, recent-message windows only rather than full history payloads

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
specs/001-obsidian-mcp-api/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── mcp-session-tools.md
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
    │   ├── session_repository.py
    │   └── message_repository.py
    ├── services/
    │   ├── agent_service.py
    │   ├── message_service.py
    │   ├── session_service.py
    │   └── vault_service.py
    ├── storage/
    │   ├── db.py
    │   └── migrations/
    └── vault/
        ├── paths.py
        ├── policy.py
        └── writer.py

tests/
├── contract/
├── integration/
└── unit/

pyproject.toml
```

**Structure Decision**: Use a single Python service under `src/obsidian_mcp/` with separate model,
service, repository, storage, and vault modules so MCP handlers stay thin and all external and
persistence boundaries remain strongly typed, while keeping deployment packaging out of current
feature scope.

## Complexity Tracking

No constitutional violations or justified exceptions are required at planning time.
