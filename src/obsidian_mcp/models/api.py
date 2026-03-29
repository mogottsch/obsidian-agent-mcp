from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, field_validator, model_validator

from obsidian_mcp.models.domain import ChangeSummary, SessionDetail, SessionSummary
from obsidian_mcp.models.errors import ErrorPayload


class SendMessageRequest(BaseModel):
    session_id: str | None = None
    title: str | None = None
    message: str

    @field_validator("message")
    @classmethod
    def _message_non_empty(cls, value: str) -> str:
        stripped = value.strip()
        if not stripped:
            raise ValueError("message must be non-empty")
        return stripped

    @field_validator("title")
    @classmethod
    def _normalize_title(cls, value: str | None) -> str | None:
        if value is None:
            return None
        stripped = value.strip()
        if not stripped:
            raise ValueError("title must be non-empty when provided")
        return stripped

    @model_validator(mode="after")
    def _require_title_for_new_session(self) -> SendMessageRequest:
        if self.session_id is None and self.title is None:
            raise ValueError("title is required when creating a new session")
        return self


class SendMessageResponse(BaseModel):
    session_id: str
    status: Literal["done", "error"]
    reply: str
    changes: ChangeSummary
    error: ErrorPayload | None = None


class GetSessionRequest(BaseModel):
    session_id: str

    @field_validator("session_id")
    @classmethod
    def _non_empty_session_id(cls, value: str) -> str:
        stripped = value.strip()
        if not stripped:
            raise ValueError("session_id must be non-empty")
        return stripped


class GetSessionResponse(SessionDetail):
    pass


class ListSessionsResponse(BaseModel):
    sessions: list[SessionSummary] = []
