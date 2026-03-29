from __future__ import annotations

import json
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from dataclasses import dataclass
from typing import Any

import mcp.server.stdio
import mcp.types as types
from mcp.server.lowlevel import Server

from obsidian_mcp.config import AppSettings
from obsidian_mcp.models.api import GetSessionRequest, ListSessionsResponse, SendMessageRequest
from obsidian_mcp.models.errors import ErrorCode, ErrorPayload, ObsidianMcpError
from obsidian_mcp.repositories.message_repository import MessageRepository
from obsidian_mcp.repositories.run_repository import RunRepository
from obsidian_mcp.repositories.session_repository import SessionRepository
from obsidian_mcp.services.copilot_service import CopilotService
from obsidian_mcp.services.message_service import MessageService
from obsidian_mcp.services.session_service import SessionService
from obsidian_mcp.storage.db import Database
from obsidian_mcp.vault.policy import VaultPolicy


@dataclass
class AppContext:
    settings: AppSettings
    database: Database
    session_service: SessionService
    message_service: MessageService


def build_tools() -> list[types.Tool]:
    return [
        types.Tool(
            name="send_message",
            description="Create or continue a session",
            inputSchema={
                "type": "object",
                "properties": {
                    "session_id": {"type": "string"},
                    "title": {"type": "string"},
                    "message": {"type": "string"},
                },
                "required": ["message"],
            },
        ),
        types.Tool(
            name="list_sessions",
            description="List resumable sessions",
            inputSchema={"type": "object", "properties": {}},
        ),
        types.Tool(
            name="get_session",
            description="Get one session with recent context",
            inputSchema={
                "type": "object",
                "properties": {"session_id": {"type": "string"}},
                "required": ["session_id"],
            },
        ),
    ]


def error_response_payload(session_id: str, payload: ErrorPayload) -> dict[str, Any]:
    return {
        "session_id": session_id,
        "status": "error",
        "reply": "",
        "changes": {"created": [], "updated": [], "deleted": []},
        "error": payload.model_dump(mode="json"),
    }


async def execute_tool(
    context: AppContext,
    name: str,
    payload: dict[str, Any],
) -> types.CallToolResult:
    try:
        if name == "send_message":
            request = SendMessageRequest.model_validate(payload)
            response = await context.message_service.send_message(request)
            return _result(response.model_dump(mode="json"))
        if name == "list_sessions":
            response = ListSessionsResponse(sessions=await context.session_service.list_summaries())
            return _result(response.model_dump(mode="json"))
        if name == "get_session":
            request = GetSessionRequest.model_validate(payload)
            response = await context.session_service.get_detail(request.session_id)
            return _result(response.model_dump(mode="json"))
        return _error(ErrorPayload(code=ErrorCode.INVALID_INPUT, message=f"Unknown tool: {name}"))
    except ObsidianMcpError as exc:
        if name == "send_message":
            return _result(
                error_response_payload(str(payload.get("session_id") or ""), exc.to_payload())
            )
        return _error(exc.to_payload())
    except ValueError as exc:
        error_payload = ErrorPayload(code=ErrorCode.INVALID_INPUT, message=str(exc))
        if name == "send_message":
            return _result(
                error_response_payload(str(payload.get("session_id") or ""), error_payload)
            )
        return _error(error_payload)


def create_server(
    settings: AppSettings, copilot_service_override: CopilotService | None = None
) -> Server:
    @asynccontextmanager
    async def lifespan(_: Server) -> AsyncIterator[AppContext]:
        database = Database(settings)
        await database.initialize()
        policy = VaultPolicy(settings)
        session_repository = SessionRepository(database)
        message_repository = MessageRepository(database)
        run_repository = RunRepository(database)
        session_service = SessionService(
            settings,
            session_repository,
            message_repository,
            run_repository,
        )
        copilot_service = copilot_service_override or CopilotService(settings, policy)
        message_service = MessageService(
            settings,
            session_service,
            message_repository,
            run_repository,
            copilot_service,
            policy,
        )
        try:
            yield AppContext(
                settings=settings,
                database=database,
                session_service=session_service,
                message_service=message_service,
            )
        finally:
            await copilot_service.stop()
            await database.dispose()

    server = Server("obsidian-mcp", lifespan=lifespan)

    @server.list_tools()
    async def list_tools() -> list[types.Tool]:
        return build_tools()

    @server.call_tool()
    async def call_tool(name: str, arguments: dict[str, Any] | None) -> types.CallToolResult:
        return await execute_tool(server.request_context.lifespan_context, name, arguments or {})

    _ = (list_tools, call_tool)

    return server


def _result(data: dict[str, Any]) -> types.CallToolResult:
    return types.CallToolResult(
        content=[types.TextContent(type="text", text=json.dumps(data, default=str))],
        structuredContent=data,
    )


def _error(payload: ErrorPayload) -> types.CallToolResult:
    data = payload.model_dump(mode="json")
    return types.CallToolResult(
        content=[types.TextContent(type="text", text=json.dumps(data))],
        structuredContent=data,
        isError=True,
    )


async def run_stdio_server(
    settings: AppSettings, copilot_service: CopilotService | None = None
) -> None:
    server = create_server(settings, copilot_service_override=copilot_service)
    async with mcp.server.stdio.stdio_server() as (read_stream, write_stream):
        await server.run(read_stream, write_stream, server.create_initialization_options())
