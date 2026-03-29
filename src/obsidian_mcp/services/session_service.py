from __future__ import annotations

import uuid
from datetime import UTC, datetime

from obsidian_mcp.config import AppSettings
from obsidian_mcp.models.domain import SessionDetail, SessionRecord, SessionSummary
from obsidian_mcp.models.errors import SessionNotFoundError
from obsidian_mcp.repositories.message_repository import MessageRepository
from obsidian_mcp.repositories.run_repository import RunRepository
from obsidian_mcp.repositories.session_repository import SessionRepository


class SessionService:
    def __init__(
        self,
        settings: AppSettings,
        session_repository: SessionRepository,
        message_repository: MessageRepository,
        run_repository: RunRepository,
    ) -> None:
        self._settings = settings
        self._session_repository = session_repository
        self._message_repository = message_repository
        self._run_repository = run_repository

    async def create_session(
        self,
        title: str,
        preview: str,
        copilot_session_id: str,
        now: datetime | None = None,
    ) -> SessionRecord:
        timestamp = now or datetime.now(UTC).replace(tzinfo=None)
        session = SessionRecord(
            session_id=f"sess_{uuid.uuid4().hex[:12]}",
            copilot_session_id=copilot_session_id,
            title=title,
            created_at=timestamp,
            updated_at=timestamp,
            preview=preview,
        )
        return await self._session_repository.create(session)

    async def get_existing(self, session_id: str) -> SessionRecord:
        session = await self._session_repository.get(session_id)
        if session is None:
            raise SessionNotFoundError(session_id)
        return session

    async def list_summaries(self) -> list[SessionSummary]:
        return await self._session_repository.list_recent()

    async def update_metadata(self, session_id: str, reply: str) -> None:
        preview = self.build_preview(reply)
        now = datetime.now(UTC).replace(tzinfo=None)
        await self._session_repository.update_metadata(session_id, now, preview)

    async def get_detail(self, session_id: str) -> SessionDetail:
        session = await self.get_existing(session_id)
        recent_messages = await self._message_repository.list_recent(
            session_id,
            self._settings.recent_message_limit,
        )
        change_summary = await self._run_repository.get_latest_change_summary(session_id)
        return SessionDetail(
            session_id=session.session_id,
            title=session.title,
            created_at=session.created_at,
            updated_at=session.updated_at,
            preview=session.preview,
            recent_messages=recent_messages,
            changes=change_summary,
        )

    @staticmethod
    def build_preview(reply: str) -> str:
        return reply.strip().replace("\n", " ")[:120] or "No reply"
