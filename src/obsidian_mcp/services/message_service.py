from __future__ import annotations

import asyncio
import hashlib
import logging
import uuid
from collections import defaultdict
from datetime import UTC, datetime
from pathlib import Path

from obsidian_mcp.config import AppSettings
from obsidian_mcp.models.api import SendMessageRequest, SendMessageResponse
from obsidian_mcp.models.domain import ChangeSummary, MessageRecord, RunRecord
from obsidian_mcp.models.errors import ConflictError, ObsidianMcpError
from obsidian_mcp.repositories.message_repository import MessageRepository
from obsidian_mcp.repositories.run_repository import RunRepository
from obsidian_mcp.services.copilot_service import CopilotService
from obsidian_mcp.services.session_service import SessionService
from obsidian_mcp.vault.policy import VaultPolicy

logger = logging.getLogger(__name__)


class MessageService:
    def __init__(
        self,
        settings: AppSettings,
        session_service: SessionService,
        message_repository: MessageRepository,
        run_repository: RunRepository,
        copilot_service: CopilotService,
        policy: VaultPolicy,
    ) -> None:
        self._settings = settings
        self._session_service = session_service
        self._message_repository = message_repository
        self._run_repository = run_repository
        self._copilot_service = copilot_service
        self._policy = policy
        self._guard = asyncio.Lock()
        self._session_locks: dict[str, asyncio.Lock] = defaultdict(asyncio.Lock)

    async def send_message(self, request: SendMessageRequest) -> SendMessageResponse:
        lock_key = request.session_id or f"pending:{request.title or 'untitled'}"
        session_lock = await self._acquire_session_lock(lock_key)
        try:
            session_id, copilot_session_id, create = await self._resolve_session(request)
            now = self._now()
            user_message = await self._message_repository.add_message(
                MessageRecord(
                    session_id=session_id,
                    role="user",
                    content=request.message,
                    created_at=now,
                )
            )
            run = await self._run_repository.create_run(
                RunRecord(
                    run_id=f"run_{uuid.uuid4().hex[:12]}",
                    session_id=session_id,
                    message_id=user_message.message_id,
                    started_at=now,
                    completed_at=None,
                    status="running",
                    backend_status="running",
                )
            )
            before_snapshot = self.snapshot_vault()
            completed_at = now
            run_status = "error"
            backend_status = "error"
            reply = ""
            change_summary = ChangeSummary()
            try:
                agent_response = await self._copilot_service.run_prompt(
                    copilot_session_id=copilot_session_id,
                    prompt=request.message,
                    run_id=run.run_id,
                    create=create,
                )
                change_summary = self.diff_snapshots(before_snapshot, self.snapshot_vault())
                completed_at = self._now()
                run_status = "done"
                backend_status = agent_response.backend_status
                reply = agent_response.reply
                await self._message_repository.add_message(
                    MessageRecord(
                        session_id=session_id,
                        role="assistant",
                        content=agent_response.reply,
                        created_at=completed_at,
                    )
                )
                await self._run_repository.replace_change_summary(
                    session_id=session_id,
                    run_id=run.run_id,
                    change_summary=change_summary,
                    recorded_at=completed_at,
                )
                await self._session_service.update_metadata(session_id, agent_response.reply)
                logger.info("session_message_complete", extra={"session_id": session_id})
            finally:
                await self._run_repository.complete_run(
                    run_id=run.run_id,
                    completed_at=completed_at,
                    status=run_status,
                    backend_status=backend_status,
                )
            return SendMessageResponse(
                session_id=session_id,
                status="done",
                reply=reply,
                changes=change_summary,
            )
        finally:
            session_lock.release()

    async def _resolve_session(self, request: SendMessageRequest) -> tuple[str, str, bool]:
        if request.session_id is not None:
            session = await self._session_service.get_existing(request.session_id)
            return session.session_id, session.copilot_session_id, False
        copilot_session_id = await self._copilot_service.create_copilot_session(
            request.title or "Untitled"
        )
        preview = self._session_service.build_preview(request.message)
        session = await self._session_service.create_session(
            title=request.title or "Untitled",
            preview=preview,
            copilot_session_id=copilot_session_id,
        )
        return session.session_id, session.copilot_session_id, True

    def snapshot_vault(self) -> dict[str, str]:
        snapshot: dict[str, str] = {}
        root = self._settings.vault_path
        for path in root.rglob("*"):
            if path.is_dir():
                continue
            relative_path = path.relative_to(root).as_posix()
            try:
                self._policy.resolve(relative_path)
            except ObsidianMcpError:
                continue
            snapshot[relative_path] = self._hash_file(path)
        return snapshot

    def diff_snapshots(
        self,
        before_snapshot: dict[str, str],
        after_snapshot: dict[str, str],
    ) -> ChangeSummary:
        before_paths = set(before_snapshot)
        after_paths = set(after_snapshot)
        created = sorted(after_paths - before_paths)
        deleted = sorted(before_paths - after_paths)
        updated = sorted(
            path
            for path in before_paths & after_paths
            if before_snapshot[path] != after_snapshot[path]
        )
        return ChangeSummary(created=created, updated=updated, deleted=deleted)

    @staticmethod
    def _hash_file(path: Path) -> str:
        digest = hashlib.sha256()
        with path.open("rb") as handle:
            while chunk := handle.read(65536):
                digest.update(chunk)
        return digest.hexdigest()

    @staticmethod
    def _now() -> datetime:
        return datetime.now(UTC).replace(tzinfo=None)

    async def _acquire_session_lock(self, session_id: str) -> asyncio.Lock:
        async with self._guard:
            session_lock = self._session_locks[session_id]
            if session_lock.locked():
                raise ConflictError(session_id)
            await session_lock.acquire()
            return session_lock
