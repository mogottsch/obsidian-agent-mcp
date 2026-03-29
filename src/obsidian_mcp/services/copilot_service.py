from __future__ import annotations

import logging
import uuid
from dataclasses import dataclass, field

from copilot import CopilotClient
from copilot.generated.session_events import PermissionRequest, SessionEvent
from copilot.types import GetAuthStatusResponse, PermissionRequestResult

from obsidian_mcp.config import AppSettings
from obsidian_mcp.models.domain import ChangeSummary
from obsidian_mcp.models.errors import (
    AuthRequiredError,
    BackendUnavailableError,
    ProtectedPathError,
)
from obsidian_mcp.vault.policy import VaultPolicy

logger = logging.getLogger(__name__)


@dataclass
class CopilotRunResult:
    reply: str
    backend_status: str
    change_summary: ChangeSummary = field(default_factory=ChangeSummary)


class CopilotService:
    def __init__(
        self,
        settings: AppSettings,
        policy: VaultPolicy,
        client: CopilotClient | None = None,
    ) -> None:
        self._settings = settings
        self._policy = policy
        self._client = client or CopilotClient(auto_start=False)

    async def ensure_ready(self) -> None:
        await self._client.start()
        auth_status: GetAuthStatusResponse = await self._client.get_auth_status()
        if not auth_status.isAuthenticated:
            raise AuthRequiredError()

    async def stop(self) -> None:
        await self._client.stop()

    async def create_copilot_session(self, title: str) -> str:
        session_id = f"copilot_{uuid.uuid4().hex[:12]}"
        logger.info(
            "copilot_session_created", extra={"copilot_session_id": session_id, "title": title}
        )
        return session_id

    async def run_prompt(
        self,
        copilot_session_id: str,
        prompt: str,
        run_id: str,
        create: bool = False,
    ) -> CopilotRunResult:
        await self.ensure_ready()
        if create:
            session = await self._client.create_session(
                session_id=copilot_session_id,
                model=self._settings.selected_model,
                working_directory=str(self._settings.vault_path),
                on_permission_request=self._permission_handler,
                infinite_sessions={"enabled": True},
                on_event=lambda event: self._handle_event(run_id, event),
            )
        else:
            session = await self._client.resume_session(
                copilot_session_id,
                model=self._settings.selected_model,
                working_directory=str(self._settings.vault_path),
                on_permission_request=self._permission_handler,
                infinite_sessions={"enabled": True},
                on_event=lambda event: self._handle_event(run_id, event),
            )
        try:
            response = await session.send_and_wait(prompt, timeout=120.0)
            reply = self._extract_reply(response)
            return CopilotRunResult(
                reply=reply,
                backend_status="completed",
            )
        finally:
            await session.disconnect()

    def _handle_event(self, run_id: str, event: SessionEvent) -> None:
        logger.info("copilot_event", extra={"run_id": run_id, "event_type": str(event.type)})

    def _permission_handler(
        self,
        request: PermissionRequest,
        _metadata: dict[str, str],
    ) -> PermissionRequestResult:
        if request.path:
            path = request.path
            try:
                self._policy.resolve(path)
            except ProtectedPathError:
                return PermissionRequestResult(
                    kind="denied-by-rules", message="protected path denied"
                )
        return PermissionRequestResult(kind="approved")

    @staticmethod
    def _extract_reply(response: SessionEvent | None) -> str:
        if response is None or response.data.content is None:
            raise BackendUnavailableError("copilot returned no assistant content")
        return response.data.content
