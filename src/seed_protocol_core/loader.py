"""Lightweight loader helpers — file reading, format detection, batch ops.

Premium SaaS uses a richer interactive chat loader. This is the public,
network-free version: just file I/O.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Iterable

import yaml

from seed_protocol_core.core import SeedFile


def load_seed(path: str | Path) -> SeedFile:
    """Convenience wrapper around `SeedFile.load`."""
    return SeedFile.load(path)


def load_many(paths: Iterable[str | Path]) -> list[SeedFile]:
    """Load multiple SEED files at once."""
    return [SeedFile.load(p) for p in paths]


def parse_seed_string(content: str, fmt: str | None = None) -> SeedFile:
    """Parse a SEED file from an in-memory string (no disk).

    Args:
        content: Raw JSON or YAML text.
        fmt: 'json' or 'yaml'. Auto-detect if None.
    """
    if fmt == "json":
        data = json.loads(content)
    elif fmt in ("yaml", "yml"):
        data = yaml.safe_load(content)
    else:
        try:
            data = json.loads(content)
        except json.JSONDecodeError:
            data = yaml.safe_load(content)

    if not isinstance(data, dict):
        raise ValueError(
            f"SEED content must parse to an object, got {type(data).__name__}"
        )
    return SeedFile.from_dict(data)


def detect_format(path: str | Path) -> str:
    """Return 'json' or 'yaml' based on file extension or content sniff."""
    p = Path(path)
    suffix = p.suffix.lower()
    if suffix == ".json":
        return "json"
    if suffix in (".yaml", ".yml"):
        return "yaml"

    try:
        json.loads(p.read_text(encoding="utf-8"))
        return "json"
    except (json.JSONDecodeError, FileNotFoundError):
        return "yaml"


def list_examples() -> list[Path]:
    """Return paths to bundled example SEED files (if installed alongside)."""
    candidates = [
        Path(__file__).parent.parent.parent / "examples",
        Path.cwd() / "examples",
    ]
    for d in candidates:
        if d.exists():
            return sorted(d.glob("*.seed.json"))
    return []


def summarize_seed(seed: SeedFile) -> dict[str, Any]:
    """Return a tiny dict suitable for logging or table display."""
    sections_present = [k for k, v in seed.data.items() if v]
    return {
        "name": seed.name,
        "role": seed.role,
        "version": seed.version,
        "sections": len(sections_present),
        "section_names": sections_present[:10],
        "valid": seed.is_valid(),
        "source": str(seed.source_path) if seed.source_path else None,
    }
