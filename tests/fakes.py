from __future__ import annotations

from collections.abc import Awaitable, Callable
from dataclasses import dataclass

from obsidian_mcp.models.domain import ChangeSummary
from obsidian_mcp.services.copilot_service import CopilotRunResult


class FakeCopilotService:
    def __init__(self) -> None:
        self.created_titles: list[str] = []
        self.prompts: list[tuple[str, str, str]] = []
        self.reply = "Done"
        self.backend_status = "completed"
        self.on_run: Callable[[str, str, str], Awaitable[None] | None] | None = None
        self._counter = 0

    async def create_copilot_session(self, title: str) -> str:
        self.created_titles.append(title)
        self._counter += 1
        return f"copilot_test_{self._counter}"

    async def run_prompt(
        self,
        copilot_session_id: str,
        prompt: str,
        run_id: str,
        create: bool = False,
    ) -> CopilotRunResult:
        _ = create
        self.prompts.append((copilot_session_id, prompt, run_id))
        if self.on_run is not None:
            result = self.on_run(copilot_session_id, prompt, run_id)
            if result is not None:
                await result
        return CopilotRunResult(
            reply=self.reply,
            backend_status=self.backend_status,
            change_summary=ChangeSummary(),
        )

    async def stop(self) -> None:
        return None


@dataclass
class FakeAuthStatus:
    isAuthenticated: bool


@dataclass
class FakeEventData:
    content: str | None


@dataclass
class FakeEvent:
    type: str
    data: FakeEventData


class FakeCopilotSession:
    def __init__(self, response: FakeEvent | None) -> None:
        self.response = response
        self.sent_prompts: list[tuple[str, float]] = []
        self.disconnected = False

    async def send_and_wait(self, prompt: str, **kwargs: object) -> FakeEvent | None:
        timeout_value = kwargs.get("timeout", 0.0)
        assert isinstance(timeout_value, float)
        self.sent_prompts.append((prompt, timeout_value))
        return self.response

    async def disconnect(self) -> None:
        self.disconnected = True


class FakeCopilotClient:
    def __init__(
        self,
        auth_status: FakeAuthStatus,
        create_session: FakeCopilotSession | None = None,
        resume_session: FakeCopilotSession | None = None,
    ) -> None:
        self.auth_status = auth_status
        self.create_session_result = create_session or FakeCopilotSession(None)
        self.resume_session_result = resume_session or FakeCopilotSession(
            FakeEvent(type="assistant", data=FakeEventData(content="ok"))
        )
        self.started = 0
        self.stopped = 0
        self.create_calls: list[dict[str, object]] = []
        self.resume_calls: list[dict[str, object]] = []

    async def start(self) -> None:
        self.started += 1

    async def stop(self) -> None:
        self.stopped += 1

    async def get_auth_status(self) -> FakeAuthStatus:
        return self.auth_status

    async def create_session(self, **kwargs: object) -> FakeCopilotSession:
        self.create_calls.append(kwargs)
        return self.create_session_result

    async def resume_session(self, session_id: str, **kwargs: object) -> FakeCopilotSession:
        call = {"session_id": session_id, **kwargs}
        self.resume_calls.append(call)
        return self.resume_session_result
