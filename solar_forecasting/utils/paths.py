"""Resolve archived path labels without translating scientific values.

CSV/JSON identifiers, original ZIP member names and serialized class references
remain stable. Apply these helpers to the file-system path only.
"""

from __future__ import annotations

from functools import lru_cache
import json
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[2]
_REGISTRY = Path(__file__).with_name("legacy_paths.json")


@lru_cache(maxsize=1)
def _components() -> dict[str, dict[str, str]]:
    return json.loads(_REGISTRY.read_text(encoding="utf-8"))


def directory_name(value: str) -> str:
    """Return the current directory for a recorded run ID or folder name."""
    return _components()["directories"].get(value, value)


def project_path(value: str | Path) -> Path:
    """Resolve a repository-relative path or a local path under this checkout.

    Paths outside the checkout retain their original meaning. This function
    translates names only. Callers processing untrusted paths must still check
    containment at the point of use.
    """
    path = Path(value)
    if path.is_absolute():
        if not path.is_relative_to(_ROOT):
            return path
        return _ROOT / project_path(path.relative_to(_ROOT))
    if not path.parts:
        return path
    *parents, leaf = path.parts
    leaf = _components()["files"].get(leaf, directory_name(leaf))
    return Path(*(directory_name(part) for part in parents), leaf)
