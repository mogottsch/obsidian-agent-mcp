from __future__ import annotations

from enum import StrEnum

from pydantic import BaseModel


class ErrorCode(StrEnum):
    INVALID_INPUT = "invalid_input"
    SESSION_NOT_FOUND = "session_not_found"
    BACKEND_UNAVAILABLE = "backend_unavailable"
    INTERNAL_ERROR = "internal_error"
    CONFLICT = "session_conflict"
    PROTECTED_PATH = "protected_path"
    AUTH_REQUIRED = "auth_required"


class ErrorPayload(BaseModel):
    code: ErrorCode
    message: str


class ObsidianMcpError(Exception):
    def __init__(self, code: ErrorCode, message: str) -> None:
        super().__init__(message)
        self.code = code
        self.message = message

    def to_payload(self) -> ErrorPayload:
        return ErrorPayload(code=self.code, message=self.message)


class InvalidInputError(ObsidianMcpError):
    def __init__(self, message: str) -> None:
        super().__init__(ErrorCode.INVALID_INPUT, message)


class SessionNotFoundError(ObsidianMcpError):
    def __init__(self, session_id: str) -> None:
        super().__init__(ErrorCode.SESSION_NOT_FOUND, f"No session exists for {session_id}")


class BackendUnavailableError(ObsidianMcpError):
    def __init__(self, message: str) -> None:
        super().__init__(ErrorCode.BACKEND_UNAVAILABLE, message)


class ConflictError(ObsidianMcpError):
    def __init__(self, session_id: str) -> None:
        super().__init__(ErrorCode.CONFLICT, f"Session {session_id} is busy, retry the request")


class ProtectedPathError(ObsidianMcpError):
    def __init__(self, path: str) -> None:
        super().__init__(ErrorCode.PROTECTED_PATH, f"Path is protected: {path}")


class AuthRequiredError(ObsidianMcpError):
    def __init__(self) -> None:
        super().__init__(ErrorCode.AUTH_REQUIRED, "GitHub Copilot authentication is required")


def ensure(condition: bool, message: str) -> None:
    if not condition:
        raise InvalidInputError(message)
