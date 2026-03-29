from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel


class SessionRow(BaseModel):
    session_id: str
    copilot_session_id: str
    title: str
    created_at: datetime
    updated_at: datetime
    preview: str


class MessageRow(BaseModel):
    message_id: int
    session_id: str
    role: str
    content: str
    created_at: datetime


class ChangeSummaryRow(BaseModel):
    session_id: str
    run_id: str
    created_json: str
    updated_json: str
    deleted_json: str
    recorded_at: datetime


class RunRow(BaseModel):
    run_id: str
    session_id: str
    message_id: int | None = None
    started_at: datetime
    completed_at: datetime | None = None
    status: str
    backend_status: str


class VaultActionRow(BaseModel):
    action_id: int
    run_id: str
    action: str
    path: str
    changed: bool
    recorded_at: datetime
