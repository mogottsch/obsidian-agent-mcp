from __future__ import annotations

import json
import logging
from datetime import datetime
from typing import cast

from sqlalchemy import delete, desc, insert, select, update
from sqlalchemy.dialects.sqlite import insert as sqlite_insert

from obsidian_mcp.models.domain import ChangeSummary, RunRecord, VaultActionRecord
from obsidian_mcp.storage.db import Database, change_summaries_table, run_table, vault_actions_table

logger = logging.getLogger(__name__)


class RunRepository:
    def __init__(self, database: Database) -> None:
        self._database = database

    async def create_run(self, run: RunRecord) -> RunRecord:
        logger.info("run_repo_create", extra={"run_id": run.run_id, "session_id": run.session_id})
        async with self._database.session() as db_session:
            await db_session.execute(insert(run_table).values(**run.model_dump()))
            await db_session.commit()
        return run

    async def complete_run(
        self, run_id: str, completed_at: datetime, status: str, backend_status: str
    ) -> None:
        async with self._database.session() as db_session:
            await db_session.execute(
                update(run_table)
                .where(run_table.c.run_id == run_id)
                .values(completed_at=completed_at, status=status, backend_status=backend_status)
            )
            await db_session.commit()

    async def attach_message(self, run_id: str, message_id: int) -> None:
        async with self._database.session() as db_session:
            await db_session.execute(
                update(run_table).where(run_table.c.run_id == run_id).values(message_id=message_id)
            )
            await db_session.commit()

    async def add_action(self, action: VaultActionRecord) -> VaultActionRecord:
        async with self._database.session() as db_session:
            result = await db_session.execute(
                insert(vault_actions_table)
                .values(
                    run_id=action.run_id,
                    action=action.action,
                    path=action.path,
                    changed=1 if action.changed else 0,
                    recorded_at=action.recorded_at,
                )
                .returning(vault_actions_table.c.action_id)
            )
            await db_session.commit()
        action.action_id = cast(int, result.scalar_one())
        return action

    async def replace_change_summary(
        self,
        session_id: str,
        run_id: str,
        change_summary: ChangeSummary,
        recorded_at: datetime,
    ) -> None:
        values = {
            "session_id": session_id,
            "run_id": run_id,
            "created_json": json.dumps(change_summary.created),
            "updated_json": json.dumps(change_summary.updated),
            "deleted_json": json.dumps(change_summary.deleted),
            "recorded_at": recorded_at,
        }
        async with self._database.session() as db_session:
            statement = sqlite_insert(change_summaries_table).values(**values)
            statement = statement.on_conflict_do_update(
                index_elements=[change_summaries_table.c.session_id],
                set_=values,
            )
            await db_session.execute(statement)
            await db_session.commit()

    async def get_latest_change_summary(self, session_id: str) -> ChangeSummary:
        async with self._database.session() as db_session:
            result = await db_session.execute(
                select(change_summaries_table).where(
                    change_summaries_table.c.session_id == session_id
                )
            )
            row = result.mappings().first()
        if row is None:
            return ChangeSummary()
        return ChangeSummary(
            created=json.loads(row["created_json"]),
            updated=json.loads(row["updated_json"]),
            deleted=json.loads(row["deleted_json"]),
        )

    async def list_actions_for_run(self, run_id: str) -> list[VaultActionRecord]:
        async with self._database.session() as db_session:
            result = await db_session.execute(
                select(vault_actions_table)
                .where(vault_actions_table.c.run_id == run_id)
                .order_by(
                    desc(vault_actions_table.c.recorded_at), desc(vault_actions_table.c.action_id)
                )
            )
            rows = result.mappings().all()
        actions = [
            VaultActionRecord(
                action_id=row["action_id"],
                run_id=row["run_id"],
                action=row["action"],
                path=row["path"],
                changed=bool(row["changed"]),
                recorded_at=row["recorded_at"],
            )
            for row in rows
        ]
        actions.reverse()
        return actions

    async def clear_session_runs(self, session_id: str) -> None:
        async with self._database.session() as db_session:
            await db_session.execute(delete(run_table).where(run_table.c.session_id == session_id))
            await db_session.commit()
