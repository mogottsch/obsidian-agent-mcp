from __future__ import annotations

import logging
from datetime import datetime

from sqlalchemy import desc, insert, select, update

from obsidian_mcp.models.domain import SessionRecord, SessionSummary
from obsidian_mcp.storage.db import Database, sessions_table

logger = logging.getLogger(__name__)


class SessionRepository:
    def __init__(self, database: Database) -> None:
        self._database = database

    async def create(self, session: SessionRecord) -> SessionRecord:
        logger.info("session_repo_create", extra={"session_id": session.session_id})
        async with self._database.session() as db_session:
            await db_session.execute(insert(sessions_table).values(**session.model_dump()))
            await db_session.commit()
        return session

    async def get(self, session_id: str) -> SessionRecord | None:
        logger.info("session_repo_get", extra={"session_id": session_id})
        async with self._database.session() as db_session:
            result = await db_session.execute(
                select(sessions_table).where(sessions_table.c.session_id == session_id)
            )
            row = result.mappings().first()
        if row is None:
            return None
        return SessionRecord.model_validate(dict(row))

    async def list_recent(self) -> list[SessionSummary]:
        logger.info("session_repo_list")
        async with self._database.session() as db_session:
            result = await db_session.execute(
                select(sessions_table).order_by(desc(sessions_table.c.updated_at))
            )
            rows = result.mappings().all()
        return [
            SessionSummary.model_validate(
                {
                    "session_id": row["session_id"],
                    "title": row["title"],
                    "updated_at": row["updated_at"],
                    "preview": row["preview"],
                }
            )
            for row in rows
        ]

    async def update_metadata(self, session_id: str, updated_at: datetime, preview: str) -> None:
        logger.info("session_repo_update", extra={"session_id": session_id})
        async with self._database.session() as db_session:
            await db_session.execute(
                update(sessions_table)
                .where(sessions_table.c.session_id == session_id)
                .values(updated_at=updated_at, preview=preview)
            )
            await db_session.commit()

    async def get_by_copilot_session_id(self, copilot_session_id: str) -> SessionRecord | None:
        async with self._database.session() as db_session:
            result = await db_session.execute(
                select(sessions_table).where(
                    sessions_table.c.copilot_session_id == copilot_session_id
                )
            )
            row = result.mappings().first()
        if row is None:
            return None
        return SessionRecord.model_validate(dict(row))
