from __future__ import annotations

from typing import Any, cast

import mcp.types as types
from fakes import FakeCopilotService

from obsidian_mcp.config import AppSettings
from obsidian_mcp.mcp_server import AppContext, execute_tool
from obsidian_mcp.repositories.message_repository import MessageRepository
from obsidian_mcp.repositories.run_repository import RunRepository
from obsidian_mcp.repositories.session_repository import SessionRepository
from obsidian_mcp.services.copilot_service import CopilotService
from obsidian_mcp.services.message_service import MessageService
from obsidian_mcp.services.session_service import SessionService
from obsidian_mcp.storage.db import Database
from obsidian_mcp.vault.policy import VaultPolicy


async def _build_context(
    settings: AppSettings,
    fake_copilot_service: FakeCopilotService,
) -> tuple[AppContext, Database]:
    database = Database(settings)
    await database.initialize()
    session_repository = SessionRepository(database)
    message_repository = MessageRepository(database)
    run_repository = RunRepository(database)
    session_service = SessionService(
        settings,
        session_repository,
        message_repository,
        run_repository,
    )
    message_service = MessageService(
        settings,
        session_service,
        message_repository,
        run_repository,
        cast(CopilotService, fake_copilot_service),
        VaultPolicy(settings),
    )
    return (
        AppContext(
            settings=settings,
            database=database,
            session_service=session_service,
            message_service=message_service,
        ),
        database,
    )


def _structured(result: types.CallToolResult) -> dict[str, Any]:
    content = result.structuredContent
    assert isinstance(content, dict)
    return content


async def test_send_message_reports_filesystem_diff(
    settings: AppSettings,
    fake_copilot_service: FakeCopilotService,
) -> None:
    settings.vault_path.mkdir(parents=True, exist_ok=True)
    (settings.vault_path / "existing.md").write_text("before", encoding="utf-8")

    async def on_run(_copilot_session_id: str, _prompt: str, _run_id: str) -> None:
        (settings.vault_path / "existing.md").write_text("after", encoding="utf-8")
        (settings.vault_path / "created.md").write_text("new", encoding="utf-8")

    fake_copilot_service.reply = "Updated vault"
    fake_copilot_service.on_run = on_run
    context, database = await _build_context(settings, fake_copilot_service)

    result = await execute_tool(
        context,
        "send_message",
        {"title": "Vault", "message": "update the vault"},
    )

    body = _structured(result)
    assert body == {
        "session_id": body["session_id"],
        "status": "done",
        "reply": "Updated vault",
        "changes": {
            "created": ["created.md"],
            "updated": ["existing.md"],
            "deleted": [],
        },
        "error": None,
    }
    await database.dispose()


async def test_get_session_returns_recent_messages_and_latest_changes(
    settings: AppSettings,
    fake_copilot_service: FakeCopilotService,
) -> None:
    async def on_run(_copilot_session_id: str, _prompt: str, _run_id: str) -> None:
        (settings.vault_path / "note.md").write_text("hi", encoding="utf-8")

    fake_copilot_service.reply = "Created note"
    fake_copilot_service.on_run = on_run
    context, database = await _build_context(settings, fake_copilot_service)
    send_result = await execute_tool(
        context,
        "send_message",
        {"title": "Vault", "message": "create a note"},
    )
    session_id_value = _structured(send_result)["session_id"]
    assert isinstance(session_id_value, str)
    session_id = session_id_value

    result = await execute_tool(context, "get_session", {"session_id": session_id})

    body = _structured(result)
    assert body["session_id"] == session_id
    assert body["changes"] == {"created": ["note.md"], "updated": [], "deleted": []}
    messages = cast(list[dict[str, Any]], body["recent_messages"])
    assert [message["role"] for message in messages] == ["user", "assistant"]
    await database.dispose()


async def test_list_sessions_returns_most_recent_first(
    settings: AppSettings,
    fake_copilot_service: FakeCopilotService,
) -> None:
    context, database = await _build_context(settings, fake_copilot_service)

    first = await execute_tool(
        context,
        "send_message",
        {"title": "First", "message": "one"},
    )
    second = await execute_tool(
        context,
        "send_message",
        {"title": "Second", "message": "two"},
    )
    _ = first
    _ = second

    result = await execute_tool(context, "list_sessions", {})

    sessions = cast(list[dict[str, Any]], _structured(result)["sessions"])
    assert [session["title"] for session in sessions] == ["Second", "First"]
    await database.dispose()
