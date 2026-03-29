from __future__ import annotations

from pathlib import Path

from obsidian_mcp.config import AppSettings
from obsidian_mcp.models.errors import InvalidInputError, ProtectedPathError


class VaultPolicy:
    def __init__(self, settings: AppSettings) -> None:
        self._settings = settings

    def resolve(self, relative_path: str) -> Path:
        candidate = Path(relative_path)
        if candidate.is_absolute():
            raise InvalidInputError("paths must be vault-relative")
        if any(part in {"..", ""} for part in candidate.parts):
            raise InvalidInputError("paths must not escape the vault")
        if any(part in self._settings.protected_directories for part in candidate.parts):
            raise ProtectedPathError(relative_path)
        target = (self._settings.vault_path / candidate).resolve(strict=False)
        vault_root = self._settings.vault_path.resolve(strict=False)
        if vault_root not in target.parents and target != vault_root:
            raise InvalidInputError("paths must stay inside the vault")
        return target

    def normalize(self, relative_path: str) -> str:
        return Path(relative_path).as_posix()
