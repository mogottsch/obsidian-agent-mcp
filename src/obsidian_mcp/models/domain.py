from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field, field_validator


class ChangeSummary(BaseModel):
    created: list[str] = Field(default_factory=list)
    updated: list[str] = Field(default_factory=list)
    deleted: list[str] = Field(default_factory=list)


class RunRecord(BaseModel):
    run_id: str
    session_id: str
    message_id: int | None = None
    started_at: datetime
    completed_at: datetime | None = None
    status: Literal["running", "done", "error"]
    backend_status: str


class VaultActionRecord(BaseModel):
    action_id: int | None = None
    run_id: str
    action: Literal["create", "update", "delete", "noop"]
    path: str
    changed: bool
    recorded_at: datetime


class MessageRecord(BaseModel):
    message_id: int | None = None
    session_id: str
    role: Literal["user", "assistant"]
    content: str
    created_at: datetime

    @field_validator("content")
    @classmethod
    def _non_empty_content(cls, value: str) -> str:
        stripped = value.strip()
        if not stripped:
            raise ValueError("content must be non-empty")
        return stripped


class SessionRecord(BaseModel):
    session_id: str
    copilot_session_id: str
    title: str
    created_at: datetime
    updated_at: datetime
    preview: str


class SessionSummary(BaseModel):
    session_id: str
    title: str
    updated_at: datetime
    preview: str


class SessionDetail(BaseModel):
    session_id: str
    title: str
    created_at: datetime
    updated_at: datetime
    preview: str
    recent_messages: list[MessageRecord]
    changes: ChangeSummary


class AgentResponse(BaseModel):
    reply: str
    backend_status: str
    change_summary: ChangeSummary
