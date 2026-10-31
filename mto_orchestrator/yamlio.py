"""Adapter for the repository's existing offline YAML loader."""
from __future__ import annotations

import importlib.util
from copy import deepcopy
from functools import lru_cache
from pathlib import Path
from types import ModuleType

_ROOT = Path(__file__).resolve().parents[1]
_SHARED_LOADER = _ROOT / ".github" / "approval-pack" / "local_yaml.py"
_module: ModuleType | None = None


def _loader() -> ModuleType:
    global _module
    if _module is None:
        if not _SHARED_LOADER.is_file():
            raise RuntimeError(f"Shared repository YAML loader is missing: {_SHARED_LOADER}")
        spec = importlib.util.spec_from_file_location("mto_shared_local_yaml", _SHARED_LOADER)
        if spec is None or spec.loader is None:
            raise RuntimeError("Cannot load the repository YAML loader")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        _module = module
    return _module


@lru_cache(maxsize=256)
def _load_cached(path_text: str, modified_ns: int, size: int, inode: int) -> dict:
    # Cache only the exact file version. Return deep copies below because callers
    # mutate mission/state documents in memory before atomically saving them.
    return _loader().load_mapping(Path(path_text))


def load_yaml(path: Path) -> dict:
    path = Path(path).resolve(strict=True)
    stat = path.stat()
    return deepcopy(_load_cached(str(path), stat.st_mtime_ns, stat.st_size, getattr(stat, "st_ino", 0)))


def dump_yaml(value: dict) -> bytes:
    return _loader().dump_mapping(value)
