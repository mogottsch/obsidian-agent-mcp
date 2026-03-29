from __future__ import annotations

from datetime import UTC, datetime

from obsidian_mcp.config import AppSettings
from obsidian_mcp.models.domain import (
    ChangeSummary,
    MessageRecord,
    RunRecord,
    SessionRecord,
    VaultActionRecord,
)
from obsidian_mcp.repositories.message_repository import MessageRepository
from obsidian_mcp.repositories.run_repository import RunRepository
from obsidian_mcp.repositories.session_repository import SessionRepository
from obsidian_mcp.storage.db import Database


def _now() -> datetime:
    return datetime.now(UTC).replace(tzinfo=None)


async def test_session_repository_round_trip(settings: AppSettings) -> None:
    database = Database(settings)
    await database.initialize()
    repository = SessionRepository(database)
    now = _now()
    session = SessionRecord(
        session_id="sess_1",
        copilot_session_id="copilot_1",
        title="One",
        created_at=now,
        updated_at=now,
        preview="hello",
    )

    await repository.create(session)
    fetched = await repository.get("sess_1")
    by_copilot = await repository.get_by_copilot_session_id("copilot_1")
    await repository.update_metadata("sess_1", _now(), "updated")
    summaries = await repository.list_recent()

    assert fetched is not None and fetched.session_id == "sess_1"
    assert by_copilot is not None and by_copilot.copilot_session_id == "copilot_1"
    assert summaries[0].preview == "updated"
    await database.dispose()


async def test_message_repository_round_trip(settings: AppSettings) -> None:
    database = Database(settings)
    await database.initialize()
    session_repository = SessionRepository(database)
    message_repository = MessageRepository(database)
    now = _now()
    await session_repository.create(
        SessionRecord(
            session_id="sess_1",
            copilot_session_id="copilot_1",
            title="One",
            created_at=now,
            updated_at=now,
            preview="hello",
        )
    )
    await message_repository.add_message(
        MessageRecord(session_id="sess_1", role="user", content="one", created_at=now)
    )
    await message_repository.add_message(
        MessageRecord(session_id="sess_1", role="assistant", content="two", created_at=_now())
    )

    recent = await message_repository.list_recent("sess_1", 2)
    await message_repository.clear_session_messages("sess_1")
    empty = await message_repository.list_recent("sess_1", 2)

    assert [message.role for message in recent] == ["user", "assistant"]
    assert empty == []
    await database.dispose()


async def test_run_repository_round_trip(settings: AppSettings) -> None:
    database = Database(settings)
    await database.initialize()
    session_repository = SessionRepository(database)
    message_repository = MessageRepository(database)
    run_repository = RunRepository(database)
    now = _now()
    await session_repository.create(
        SessionRecord(
            session_id="sess_1",
            copilot_session_id="copilot_1",
            title="One",
            created_at=now,
            updated_at=now,
            preview="hello",
        )
    )
    message = await message_repository.add_message(
        MessageRecord(session_id="sess_1", role="user", content="one", created_at=now)
    )
    run = RunRecord(
        run_id="run_1",
        session_id="sess_1",
        message_id=None,
        started_at=now,
        completed_at=None,
        status="running",
        backend_status="running",
    )
    await run_repository.create_run(run)
    assert message.message_id is not None
    await run_repository.attach_message("run_1", message.message_id)
    action = await run_repository.add_action(
        VaultActionRecord(
            run_id="run_1",
            action="create",
            path="note.md",
            changed=True,
            recorded_at=_now(),
        )
    )
    await run_repository.complete_run("run_1", _now(), "done", "completed")
    await run_repository.replace_change_summary(
        "sess_1",
        "run_1",
        ChangeSummary(created=["note.md"], updated=[], deleted=[]),
        _now(),
    )

    summary = await run_repository.get_latest_change_summary("sess_1")
    actions = await run_repository.list_actions_for_run("run_1")
    await run_repository.clear_session_runs("sess_1")
    cleared_actions = await run_repository.list_actions_for_run("run_1")

    assert action.action_id is not None
    assert summary.created == ["note.md"]
    assert len(actions) == 1
    assert cleared_actions == []
    await database.dispose()
