from __future__ import annotations

from pathlib import Path

import pytest

from obsidian_mcp.config import AppSettings
from obsidian_mcp.models.errors import InvalidInputError, ProtectedPathError
from obsidian_mcp.vault.policy import VaultPolicy
from obsidian_mcp.vault.writer import VaultWriter


def test_vault_policy_resolves_normal_path(tmp_path: Path) -> None:
    settings = AppSettings(vault_path=tmp_path / "vault", data_path=tmp_path / "data")
    policy = VaultPolicy(settings)

    resolved = policy.resolve("notes/test.md")

    assert resolved == settings.vault_path / "notes" / "test.md"


def test_vault_policy_rejects_absolute_escape_and_protected(tmp_path: Path) -> None:
    settings = AppSettings(vault_path=tmp_path / "vault", data_path=tmp_path / "data")
    policy = VaultPolicy(settings)

    with pytest.raises(InvalidInputError):
        policy.resolve("/tmp/x")
    with pytest.raises(InvalidInputError):
        policy.resolve("../x")
    with pytest.raises(ProtectedPathError):
        policy.resolve(".obsidian/workspace.json")


def test_vault_policy_normalize_uses_posix() -> None:
    policy = VaultPolicy(AppSettings(vault_path=Path("./vault"), data_path=Path("./data")))

    assert policy.normalize("notes/example.md") == "notes/example.md"


def test_vault_writer_write_and_delete(tmp_path: Path) -> None:
    writer = VaultWriter()
    path = tmp_path / "note.md"

    existed = writer.write_text(path, "hello")
    existed_again = writer.write_text(path, "updated")
    deleted = writer.delete(path)
    deleted_again = writer.delete(path)

    assert existed is False
    assert existed_again is True
    assert deleted is True
    assert deleted_again is False
