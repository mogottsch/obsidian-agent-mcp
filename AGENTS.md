# obsidian-agent-mcp Development Guidelines

Auto-generated from all feature plans. Last updated: 2026-03-29

## Active Technologies
- SQLite in WAL mode for session state, Copilot session identifiers, per-run change journals, and message history; one configured Obsidian vault on disk (002-copilot-vault-agent)

- Python 3.11+ + MCP Python SDK, github-copilot-sdk, Pydantic v2, pydantic-settings, SQLAlchemy 2.x, aiosqlite, pytest, pytest-asyncio, pytest-cov, Ruff (001-obsidian-mcp-api)

## Project Structure

```text
src/
tests/
```

## Commands

uv sync
uv run pytest --cov=src --cov-report=term-missing --cov-fail-under=90
uv run ruff check
uv run ruff format --check

## Code Style

Python 3.11+: Follow standard conventions

## Recent Changes
- 002-copilot-vault-agent: Added Python 3.11+ + MCP Python SDK, github-copilot-sdk, Pydantic v2, pydantic-settings, SQLAlchemy 2.x, aiosqlite, pytest, pytest-asyncio, pytest-cov, Ruff

- 001-obsidian-mcp-api: Added Python 3.11+ + MCP Python SDK, github-copilot-sdk, Pydantic v2, pydantic-settings, SQLAlchemy 2.x, aiosqlite, pytest, pytest-asyncio, pytest-cov, Ruff

<!-- MANUAL ADDITIONS START -->
- Feature `002-copilot-vault-agent` uses GitHub Copilot SDK directly against the configured vault working directory.
- Change summaries come from per-run before/after vault snapshot diffs, not model text or internal vault MCP tools.
<!-- MANUAL ADDITIONS END -->
