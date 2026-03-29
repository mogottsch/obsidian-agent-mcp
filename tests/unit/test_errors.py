from __future__ import annotations

import pytest

from obsidian_mcp.models.errors import (
    AuthRequiredError,
    BackendUnavailableError,
    ConflictError,
    ErrorCode,
    InvalidInputError,
    ProtectedPathError,
    SessionNotFoundError,
    ensure,
)


def test_error_payloads_have_expected_codes() -> None:
    assert InvalidInputError("bad").to_payload().code == ErrorCode.INVALID_INPUT
    assert SessionNotFoundError("s1").to_payload().code == ErrorCode.SESSION_NOT_FOUND
    assert BackendUnavailableError("down").to_payload().code == ErrorCode.BACKEND_UNAVAILABLE
    assert ConflictError("s1").to_payload().code == ErrorCode.CONFLICT
    assert ProtectedPathError(".obsidian/x").to_payload().code == ErrorCode.PROTECTED_PATH
    assert AuthRequiredError().to_payload().code == ErrorCode.AUTH_REQUIRED


def test_ensure_raises_invalid_input() -> None:
    with pytest.raises(InvalidInputError, match="boom"):
        ensure(False, "boom")
