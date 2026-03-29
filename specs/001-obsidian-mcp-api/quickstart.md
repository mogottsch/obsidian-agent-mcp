# Quickstart: Obsidian MCP Session API

## Prerequisites

- Python 3.11+
- `uv`
- A writable test vault directory
- A writable data directory for SQLite and logs

## Setup

```bash
uv sync
```

## Required Environment

Set the runtime paths before starting the service:

```bash
export OBSIDIAN_MCP_VAULT_PATH="/absolute/path/to/test-vault"
export OBSIDIAN_MCP_DATA_PATH="/absolute/path/to/test-data"
```

## Run Quality Gates

```bash
uv run ruff check
uv run ruff format --check
uv run pytest --cov=src --cov-report=term-missing --cov-fail-under=90
```

## Start the Service

```bash
uv run python -m obsidian_mcp.app
```

## Verification Flow

1. Start the service with a test vault and empty data directory.
2. Call `send_message` without a session identifier and include a title.
3. Confirm a new session identifier, reply, and change summary are returned.
4. Call `list_sessions` and confirm the new session appears first.
5. Call `get_session` and confirm recent messages plus the latest change summary are returned.
6. Send two overlapping write requests for the same session and confirm one is rejected with a
   retryable failure response.
7. Attempt a write into `.obsidian/` or a sync-internal directory and confirm it is rejected.
