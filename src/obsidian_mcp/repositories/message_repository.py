from __future__ import annotations

import logging
from typing import cast

from sqlalchemy import delete, desc, insert, select

from obsidian_mcp.models.domain import MessageRecord
from obsidian_mcp.storage.db import Database, messages_table

logger = logging.getLogger(__name__)


class MessageRepository:
    def __init__(self, database: Database) -> None:
        self._database = database

    async def add_message(self, message: MessageRecord) -> MessageRecord:
        logger.info(
            "message_repo_add",
            extra={"session_id": message.session_id, "role": message.role},
        )
        async with self._database.session() as db_session:
            result = await db_session.execute(
                insert(messages_table)
                .values(
                    session_id=message.session_id,
                    role=message.role,
                    content=message.content,
                    created_at=message.created_at,
                )
                .returning(messages_table.c.message_id)
            )
            await db_session.commit()
        message.message_id = cast(int, result.scalar_one())
        return message

    async def list_recent(self, session_id: str, limit: int) -> list[MessageRecord]:
        logger.info("message_repo_list_recent", extra={"session_id": session_id})
        async with self._database.session() as db_session:
            result = await db_session.execute(
                select(messages_table)
                .where(messages_table.c.session_id == session_id)
                .order_by(desc(messages_table.c.created_at), desc(messages_table.c.message_id))
                .limit(limit)
            )
            rows = result.mappings().all()
        messages = [MessageRecord.model_validate(dict(row)) for row in rows]
        messages.reverse()
        return messages

    async def clear_session_messages(self, session_id: str) -> None:
        async with self._database.session() as db_session:
            await db_session.execute(
                delete(messages_table).where(messages_table.c.session_id == session_id)
            )
            await db_session.commit()
