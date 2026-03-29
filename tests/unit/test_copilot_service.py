from __future__ import annotations

from typing import cast

import pytest
from fakes import (
    FakeAuthStatus,
    FakeCopilotClient,
    FakeCopilotSession,
    FakeEvent,
    FakeEventData,
)

from obsidian_mcp.config import AppSettings
from obsidian_mcp.models.errors import AuthRequiredError, BackendUnavailableError
from obsidian_mcp.services import copilot_service as copilot_service_module
from obsidian_mcp.services.copilot_service import CopilotService
from obsidian_mcp.vault.policy import VaultPolicy


def _service(settings: AppSettings, client: FakeCopilotClient) -> CopilotService:
    return CopilotService(
        settings,
        VaultPolicy(settings),
        client=cast(copilot_service_module.CopilotClient, client),
    )


async def test_ensure_ready_raises_when_not_authenticated(settings: AppSettings) -> None:
    service = _service(settings, FakeCopilotClient(auth_status=FakeAuthStatus(False)))

    with pytest.raises(AuthRequiredError):
        await service.ensure_ready()


async def test_create_and_run_session(settings: AppSettings) -> None:
    create_session = FakeCopilotSession(
        FakeEvent(type="assistant", data=FakeEventData(content="reply"))
    )
    resume_session = FakeCopilotSession(
        FakeEvent(type="assistant", data=FakeEventData(content="reply"))
    )
    client = FakeCopilotClient(
        auth_status=FakeAuthStatus(True),
        create_session=create_session,
        resume_session=resume_session,
    )
    service = _service(settings, client)

    copilot_session_id = await service.create_copilot_session("Title")
    result = await service.run_prompt(copilot_session_id, "hello", "run_1", create=True)
    resumed = await service.run_prompt(copilot_session_id, "hello again", "run_2")
    await service.stop()

    assert copilot_session_id.startswith("copilot_")
    assert result.reply == "reply"
    assert resumed.reply == "reply"
    assert create_session.disconnected is True
    assert resume_session.disconnected is True
    assert client.stopped == 1
    assert len(client.create_calls) == 1
    assert len(client.resume_calls) == 1


async def test_extract_reply_raises_on_missing_content(settings: AppSettings) -> None:
    client = FakeCopilotClient(
        auth_status=FakeAuthStatus(True),
        resume_session=FakeCopilotSession(
            FakeEvent(type="assistant", data=FakeEventData(content=None))
        ),
    )
    service = _service(settings, client)

    with pytest.raises(BackendUnavailableError):
        await service.run_prompt("copilot_1", "hello", "run_1")
