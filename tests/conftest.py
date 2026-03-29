from __future__ import annotations

import sys
from pathlib import Path

import pytest

from obsidian_mcp.config import AppSettings

sys.path.append(str(Path(__file__).resolve().parent))

from fakes import FakeCopilotService


@pytest.fixture
def settings(tmp_path: Path) -> AppSettings:
    vault_path = tmp_path / "vault"
    data_path = tmp_path / "data"
    return AppSettings(vault_path=vault_path, data_path=data_path)


@pytest.fixture
def fake_copilot_service() -> FakeCopilotService:
    return FakeCopilotService()
