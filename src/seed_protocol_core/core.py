"""SeedFile — load, save, validate a .seed.json/.seed.yaml file.

This is the foundational class for the public seed-protocol-core package.
Premium engines (Atman, Purusha, Dharana, Kavach, Astro v2, etc.) live
in the proprietary seed-protocol library used by seed.abhibots.com SaaS.
"""

from __future__ import annotations

import copy
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import yaml

from seed_protocol_core.schema import (
    detect_version,
    validate_seed,
    V2_PHILOSOPHICAL_SECTIONS,
)


class SeedFile:
    """A loaded SEED personality file.

    Handles JSON/YAML I/O, schema validation, and basic merging.
    """

    def __init__(
        self, data: dict[str, Any], source_path: Path | None = None
    ) -> None:
        self._data = data
        self._source_path = source_path

    # --- Constructors -------------------------------------------------------

    @classmethod
    def load(cls, path: str | Path) -> "SeedFile":
        """Load a SEED file from disk (JSON or YAML)."""
        filepath = Path(path)
        if not filepath.exists():
            raise FileNotFoundError(f"SEED file not found: {filepath}")

        content = filepath.read_text(encoding="utf-8")
        name = filepath.name.lower()

        if name.endswith(".json"):
            data = json.loads(content)
        elif name.endswith((".yaml", ".yml")):
            data = yaml.safe_load(content)
        else:
            try:
                data = json.loads(content)
            except json.JSONDecodeError:
                data = yaml.safe_load(content)

        if not isinstance(data, dict):
            raise ValueError(
                f"SEED file must be a JSON/YAML object, got {type(data).__name__}"
            )
        return cls(data, source_path=filepath)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "SeedFile":
        """Build a SeedFile from an in-memory dict (deep-copied)."""
        return cls(copy.deepcopy(data))

    # --- Properties ---------------------------------------------------------

    @property
    def data(self) -> dict[str, Any]:
        return self._data

    @property
    def source_path(self) -> Path | None:
        return self._source_path

    @property
    def name(self) -> str:
        return self._data.get("identity", {}).get("name", "Unknown")

    @property
    def role(self) -> str:
        return self._data.get("identity", {}).get("role", "Assistant")

    @property
    def version(self) -> str:
        return self._data.get("seed_version", "unknown")

    # --- Validation ---------------------------------------------------------

    def validate(self) -> list[str]:
        """Return a list of validation errors. Empty = valid."""
        return validate_seed(self._data)

    def is_valid(self) -> bool:
        return len(self.validate()) == 0

    # --- Persistence --------------------------------------------------------

    def save(
        self, path: str | Path, fmt: str = "json", indent: int = 2
    ) -> Path:
        """Write SEED to disk. Updates `metadata.updated` timestamp."""
        filepath = Path(path)
        filepath.parent.mkdir(parents=True, exist_ok=True)

        if "metadata" not in self._data:
            self._data["metadata"] = {}
        self._data["metadata"]["updated"] = datetime.now(timezone.utc).isoformat()

        if fmt == "yaml":
            content = yaml.dump(
                self._data,
                default_flow_style=False,
                allow_unicode=True,
                sort_keys=False,
            )
        else:
            content = json.dumps(self._data, indent=indent, ensure_ascii=False)

        filepath.write_text(content, encoding="utf-8")
        self._source_path = filepath
        return filepath

    # --- Section access -----------------------------------------------------

    def get_section(self, section: str) -> Any:
        return self._data.get(section)

    def set_section(self, section: str, value: Any) -> None:
        self._data[section] = value

    def get_philosophical_sections(self) -> dict[str, Any]:
        """Return only v2/v3 philosophical sections present in this file."""
        return {
            s: self._data[s]
            for s in V2_PHILOSOPHICAL_SECTIONS
            if s in self._data and self._data[s]
        }

    def detect_version(self) -> str:
        return detect_version(self._data)

    # --- Merging ------------------------------------------------------------

    def merge(
        self, other: "SeedFile", strategy: str = "overlay"
    ) -> "SeedFile":
        """Merge another SeedFile into this one (returns new instance).

        strategy='overlay' → other wins on conflict
        strategy='preserve' → self wins
        """
        if strategy == "overlay":
            merged = _deep_merge(
                copy.deepcopy(self._data), copy.deepcopy(other._data)
            )
        else:
            merged = _deep_merge(
                copy.deepcopy(other._data), copy.deepcopy(self._data)
            )
        return SeedFile(merged)

    def __repr__(self) -> str:
        return (
            f"SeedFile(name={self.name!r}, role={self.role!r}, "
            f"version={self.version!r})"
        )


def _deep_merge(
    base: dict[str, Any], overlay: dict[str, Any]
) -> dict[str, Any]:
    """Recursive dict merge — overlay values win, except dicts merge."""
    for key, value in overlay.items():
        if (
            key in base
            and isinstance(base[key], dict)
            and isinstance(value, dict)
        ):
            base[key] = _deep_merge(base[key], value)
        else:
            base[key] = value
    return base
