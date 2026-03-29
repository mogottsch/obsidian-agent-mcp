# Quickstart: Copilot Vault Agent

## Prerequisites

- Python 3.11+
- `uv`
- A writable Obsidian vault directory for testing
- A writable data directory for SQLite state
- Working GitHub Copilot CLI authentication available to the SDK runtime

## Setup

```bash
uv sync
```

## Required Environment

```bash
export OBSIDIAN_MCP_VAULT_PATH="/absolute/path/to/test-vault"
export OBSIDIAN_MCP_DATA_PATH="/absolute/path/to/test-data"
```

## Validation Commands

```bash
uv sync
uv run ruff check
uv run ruff format --check
uv run pyright
uv run pytest --cov=src --cov-report=term-missing --cov-fail-under=90
```

## Verification Flow

1. Start the MCP service with a configured vault and authenticated Copilot runtime.
2. Send `send_message` without a session identifier and confirm a new session is created.
3. Confirm the request is executed through the Copilot-backed workflow in the vault working directory and returns a reply.
4. Verify that any created, updated, or deleted note paths in the response match actual vault
   changes.
5. Call `list_sessions` and confirm the new session appears with recent activity.
6. Call `get_session` and confirm recent messages plus the latest change summary are returned.
7. Attempt access to a protected path and confirm the operation is denied.
8. Attempt overlapping writes for the same session and confirm the second request is rejected with
   a retryable conflict result.
