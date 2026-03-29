from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from datetime import UTC, datetime
from typing import Any, cast

import mcp.types as types
import pytest

from obsidian_mcp.config import AppSettings
from obsidian_mcp.mcp_server import (
    AppContext,
    build_tools,
    create_server,
    error_response_payload,
    execute_tool,
    run_stdio_server,
)
from obsidian_mcp.models.domain import ChangeSummary, SessionDetail, SessionSummary
from obsidian_mcp.models.errors import InvalidInputError, SessionNotFoundError


class FakeMessageService:
    def __init__(self) -> None:
        self.error: Exception | None = None

    async def send_message(self, request: Any) -> Any:
        if self.error is not None:
            raise self.error

        class Response:
            def model_dump(self, mode: str = "json") -> dict[str, Any]:
                _ = mode
                return {
                    "session_id": "sess_1",
                    "status": "done",
                    "reply": request.message,
                    "changes": {"created": [], "updated": [], "deleted": []},
                    "error": None,
                }

        return Response()


class FakeSessionService:
    def __init__(self) -> None:
        self.error: Exception | None = None

    async def list_summaries(self) -> list[SessionSummary]:
        if self.error is not None:
            raise self.error
        now = datetime.now(UTC).replace(tzinfo=None)
        return [
            SessionSummary(session_id="sess_1", title="Title", updated_at=now, preview="Preview")
        ]

    async def get_detail(self, session_id: str) -> SessionDetail:
        if self.error is not None:
            raise self.error
        now = datetime.now(UTC).replace(tzinfo=None)
        return SessionDetail(
            session_id=session_id,
            title="Title",
            created_at=now,
            updated_at=now,
            preview="Preview",
            recent_messages=[],
            changes=ChangeSummary(),
        )


class FakeServerRunner:
    def __init__(self) -> None:
        self.calls = 0

    async def run(self, read_stream: object, write_stream: object, options: object) -> None:
        _ = (read_stream, write_stream, options)
        self.calls += 1

    def create_initialization_options(self) -> object:
        return object()


def _structured(result: types.CallToolResult) -> dict[str, Any]:
    content = result.structuredContent
    assert isinstance(content, dict)
    return content


def test_build_tools_contains_expected_names() -> None:
    assert [tool.name for tool in build_tools()] == ["send_message", "list_sessions", "get_session"]


def test_error_response_payload_shape() -> None:
    payload = error_response_payload("sess_1", InvalidInputError("bad").to_payload())

    assert payload["status"] == "error"
    assert payload["error"]["code"] == "invalid_input"


@pytest.mark.asyncio
async def test_execute_tool_unknown_name_returns_error(settings: AppSettings) -> None:
    context = AppContext(
        settings=settings,
        database=cast(Any, object()),
        session_service=cast(Any, object()),
        message_service=cast(Any, object()),
    )

    result = await execute_tool(context, "unknown", {})

    assert result.isError is True


@pytest.mark.asyncio
async def test_execute_tool_send_message_obisidian_error_returns_embedded_error(
    settings: AppSettings,
) -> None:
    message_service = FakeMessageService()
    message_service.error = InvalidInputError("bad")
    context = AppContext(
        settings=settings,
        database=cast(Any, object()),
        session_service=cast(Any, object()),
        message_service=cast(Any, message_service),
    )

    result = await execute_tool(context, "send_message", {"message": "x", "title": "t"})

    assert _structured(result)["status"] == "error"


@pytest.mark.asyncio
async def test_execute_tool_non_send_message_error_is_mcp_error(settings: AppSettings) -> None:
    session_service = FakeSessionService()
    session_service.error = SessionNotFoundError("missing")
    context = AppContext(
        settings=settings,
        database=cast(Any, object()),
        session_service=cast(Any, session_service),
        message_service=cast(Any, object()),
    )

    result = await execute_tool(context, "get_session", {"session_id": "missing"})

    assert result.isError is True


@pytest.mark.asyncio
async def test_execute_tool_list_sessions_success(settings: AppSettings) -> None:
    context = AppContext(
        settings=settings,
        database=cast(Any, object()),
        session_service=cast(Any, FakeSessionService()),
        message_service=cast(Any, object()),
    )

    result = await execute_tool(context, "list_sessions", {})

    assert result.isError is False
    assert len(cast(list[dict[str, Any]], _structured(result)["sessions"])) == 1


@pytest.mark.asyncio
async def test_execute_tool_value_error_maps_to_invalid_input(settings: AppSettings) -> None:
    context = AppContext(
        settings=settings,
        database=cast(Any, object()),
        session_service=cast(Any, object()),
        message_service=cast(Any, object()),
    )

    result = await execute_tool(context, "send_message", {"message": " "})

    assert _structured(result)["status"] == "error"


def test_create_server_returns_server(settings: AppSettings) -> None:
    server = create_server(settings)

    assert server.name == "obsidian-mcp"


@pytest.mark.asyncio
async def test_run_stdio_server_invokes_server_run(
    monkeypatch: pytest.MonkeyPatch,
    settings: AppSettings,
) -> None:
    runner = FakeServerRunner()

    @asynccontextmanager
    async def fake_stdio_server() -> AsyncIterator[tuple[object, object]]:
        yield object(), object()

    def fake_create_server(
        _settings: AppSettings,
        copilot_service_override: object | None = None,
    ) -> FakeServerRunner:
        _ = copilot_service_override
        return runner

    monkeypatch.setattr("obsidian_mcp.mcp_server.create_server", fake_create_server)
    monkeypatch.setattr("mcp.server.stdio.stdio_server", fake_stdio_server)

    await run_stdio_server(settings)

    assert runner.calls == 1
