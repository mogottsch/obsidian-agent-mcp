from __future__ import annotations

from typing import cast

from fakes import FakeCopilotService

from obsidian_mcp.config import AppSettings
from obsidian_mcp.repositories.message_repository import MessageRepository
from obsidian_mcp.repositories.run_repository import RunRepository
from obsidian_mcp.repositories.session_repository import SessionRepository
from obsidian_mcp.services.copilot_service import CopilotService
from obsidian_mcp.services.message_service import MessageService
from obsidian_mcp.services.session_service import SessionService
from obsidian_mcp.storage.db import Database
from obsidian_mcp.vault.policy import VaultPolicy


async def _build_service(
    settings: AppSettings, fake_copilot_service: FakeCopilotService
) -> MessageService:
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
    return MessageService(
        settings,
        session_service,
        message_repository,
        run_repository,
        cast(CopilotService, fake_copilot_service),
        VaultPolicy(settings),
    )


async def test_snapshot_ignores_protected_paths(
    settings: AppSettings,
    fake_copilot_service: FakeCopilotService,
) -> None:
    settings.vault_path.mkdir(parents=True, exist_ok=True)
    (settings.vault_path / "note.md").write_text("hello", encoding="utf-8")
    protected_dir = settings.vault_path / ".obsidian"
    protected_dir.mkdir(parents=True, exist_ok=True)
    (protected_dir / "workspace.json").write_text("{}", encoding="utf-8")
    service = await _build_service(settings, fake_copilot_service)

    snapshot = service.snapshot_vault()

    assert snapshot.keys() == {"note.md"}


async def test_diff_snapshots_reports_created_updated_deleted(
    settings: AppSettings,
    fake_copilot_service: FakeCopilotService,
) -> None:
    service = await _build_service(settings, fake_copilot_service)

    summary = service.diff_snapshots(
        before_snapshot={"keep.md": "a", "delete.md": "b", "update.md": "c"},
        after_snapshot={"keep.md": "a", "create.md": "d", "update.md": "z"},
    )

    assert summary.created == ["create.md"]
    assert summary.updated == ["update.md"]
    assert summary.deleted == ["delete.md"]
