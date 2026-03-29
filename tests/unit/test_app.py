from __future__ import annotations

from collections.abc import Coroutine
from pathlib import Path
from typing import Any

import pytest

from obsidian_mcp import app as app_module
from obsidian_mcp.config import AppSettings


def test_configure_logging_runs() -> None:
    app_module.configure_logging()


@pytest.mark.asyncio
async def test_run_uses_settings_and_server(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    calls: list[AppSettings] = []

    async def fake_run_stdio_server(settings: AppSettings) -> None:
        calls.append(settings)

    monkeypatch.setattr(app_module, "run_stdio_server", fake_run_stdio_server)
    monkeypatch.setenv("OBSIDIAN_MCP_VAULT_PATH", str(tmp_path / "vault"))
    monkeypatch.setenv("OBSIDIAN_MCP_DATA_PATH", str(tmp_path / "data"))
    await app_module.run()
    assert len(calls) == 1


def test_main_invokes_asyncio_run(monkeypatch: pytest.MonkeyPatch) -> None:
    called = {"value": False}

    def fake_run(coro: Coroutine[Any, Any, None]) -> None:
        called["value"] = True
        coro.close()

    monkeypatch.setattr(app_module.asyncio, "run", fake_run)
    app_module.main()
    assert called["value"] is True
