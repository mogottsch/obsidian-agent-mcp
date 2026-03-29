from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from sqlalchemy import Column, DateTime, ForeignKey, Integer, MetaData, String, Table, Text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from obsidian_mcp.config import AppSettings

metadata = MetaData()

sessions_table = Table(
    "sessions",
    metadata,
    Column("session_id", String(64), primary_key=True),
    Column("copilot_session_id", String(128), nullable=False, unique=True),
    Column("title", String(255), nullable=False),
    Column("created_at", DateTime(timezone=False), nullable=False),
    Column("updated_at", DateTime(timezone=False), nullable=False),
    Column("preview", Text, nullable=False),
)

messages_table = Table(
    "messages",
    metadata,
    Column("message_id", Integer, primary_key=True, autoincrement=True),
    Column(
        "session_id",
        String(64),
        ForeignKey("sessions.session_id", ondelete="CASCADE"),
        nullable=False,
    ),
    Column("role", String(32), nullable=False),
    Column("content", Text, nullable=False),
    Column("created_at", DateTime(timezone=False), nullable=False),
)

change_summaries_table = Table(
    "session_change_summaries",
    metadata,
    Column(
        "session_id",
        String(64),
        ForeignKey("sessions.session_id", ondelete="CASCADE"),
        primary_key=True,
    ),
    Column("run_id", String(64), nullable=False),
    Column("created_json", Text, nullable=False),
    Column("updated_json", Text, nullable=False),
    Column("deleted_json", Text, nullable=False),
    Column("recorded_at", DateTime(timezone=False), nullable=False),
)

run_table = Table(
    "runs",
    metadata,
    Column("run_id", String(64), primary_key=True),
    Column(
        "session_id",
        String(64),
        ForeignKey("sessions.session_id", ondelete="CASCADE"),
        nullable=False,
    ),
    Column(
        "message_id", Integer, ForeignKey("messages.message_id", ondelete="SET NULL"), nullable=True
    ),
    Column("started_at", DateTime(timezone=False), nullable=False),
    Column("completed_at", DateTime(timezone=False), nullable=True),
    Column("status", String(16), nullable=False),
    Column("backend_status", Text, nullable=False),
)

vault_actions_table = Table(
    "vault_actions",
    metadata,
    Column("action_id", Integer, primary_key=True, autoincrement=True),
    Column("run_id", String(64), ForeignKey("runs.run_id", ondelete="CASCADE"), nullable=False),
    Column("action", String(16), nullable=False),
    Column("path", Text, nullable=False),
    Column("changed", Integer, nullable=False),
    Column("recorded_at", DateTime(timezone=False), nullable=False),
)


class Database:
    def __init__(self, settings: AppSettings) -> None:
        self._settings = settings
        self._engine = create_async_engine(settings.database_url, future=True)
        self._session_factory = async_sessionmaker(self._engine, expire_on_commit=False)

    async def initialize(self) -> None:
        self._settings.ensure_directories()
        async with self._engine.begin() as connection:
            await connection.exec_driver_sql("PRAGMA foreign_keys=ON")
            await connection.exec_driver_sql("PRAGMA journal_mode=WAL")
            await connection.run_sync(metadata.create_all)

    @asynccontextmanager
    async def session(self) -> AsyncIterator[AsyncSession]:
        async with self._session_factory() as session:
            yield session

    async def dispose(self) -> None:
        await self._engine.dispose()
