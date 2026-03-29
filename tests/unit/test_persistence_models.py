from __future__ import annotations

from datetime import datetime

from obsidian_mcp.models.persistence import (
    ChangeSummaryRow,
    MessageRow,
    RunRow,
    SessionRow,
    VaultActionRow,
)


def test_persistence_models_validate() -> None:
    now = datetime.now()

    session = SessionRow(
        session_id="sess_1",
        copilot_session_id="copilot_1",
        title="Title",
        created_at=now,
        updated_at=now,
        preview="Preview",
    )
    message = MessageRow(
        message_id=1,
        session_id="sess_1",
        role="user",
        content="hello",
        created_at=now,
    )
    summary = ChangeSummaryRow(
        session_id="sess_1",
        run_id="run_1",
        created_json="[]",
        updated_json="[]",
        deleted_json="[]",
        recorded_at=now,
    )
    run = RunRow(
        run_id="run_1",
        session_id="sess_1",
        message_id=1,
        started_at=now,
        completed_at=now,
        status="done",
        backend_status="completed",
    )
    action = VaultActionRow(
        action_id=1,
        run_id="run_1",
        action="create",
        path="note.md",
        changed=True,
        recorded_at=now,
    )

    assert session.session_id == "sess_1"
    assert message.message_id == 1
    assert summary.run_id == "run_1"
    assert run.status == "done"
    assert action.path == "note.md"
