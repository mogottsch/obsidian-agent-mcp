from __future__ import annotations

from obsidian_mcp.config import AppSettings
from obsidian_mcp.models.errors import SessionNotFoundError
from obsidian_mcp.repositories.message_repository import MessageRepository
from obsidian_mcp.repositories.run_repository import RunRepository
from obsidian_mcp.repositories.session_repository import SessionRepository
from obsidian_mcp.services.session_service import SessionService
from obsidian_mcp.storage.db import Database


async def _build_session_service(settings: AppSettings) -> tuple[SessionService, Database]:
    database = Database(settings)
    await database.initialize()
    session_repository = SessionRepository(database)
    message_repository = MessageRepository(database)
    run_repository = RunRepository(database)
    service = SessionService(settings, session_repository, message_repository, run_repository)
    return service, database


async def test_session_service_create_list_and_detail(settings: AppSettings) -> None:
    service, database = await _build_session_service(settings)
    session = await service.create_session("Title", "Preview", "copilot_1")
    await service.update_metadata(session.session_id, "Assistant reply")

    detail = await service.get_detail(session.session_id)
    summaries = await service.list_summaries()

    assert detail.session_id == session.session_id
    assert detail.preview == "Assistant reply"
    assert summaries[0].session_id == session.session_id
    await database.dispose()


async def test_session_service_missing_session_raises(settings: AppSettings) -> None:
    service, database = await _build_session_service(settings)

    try:
        await service.get_existing("missing")
    except SessionNotFoundError:
        pass
    else:
        raise AssertionError("expected SessionNotFoundError")
    await database.dispose()


def test_build_preview_truncates() -> None:
    preview = SessionService.build_preview("line1\n" + "x" * 200)

    assert "\n" not in preview
    assert len(preview) == 120
