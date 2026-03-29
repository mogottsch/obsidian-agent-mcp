from __future__ import annotations

import os
import tempfile
from pathlib import Path


class VaultWriter:
    def write_text(self, path: Path, content: str) -> bool:
        existed = path.exists()
        path.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(
            "w", encoding="utf-8", dir=path.parent, delete=False
        ) as handle:
            handle.write(content)
            handle.flush()
            os.fsync(handle.fileno())
            temp_name = handle.name
        os.replace(temp_name, path)
        return existed

    def delete(self, path: Path) -> bool:
        if not path.exists():
            return False
        path.unlink()
        return True
