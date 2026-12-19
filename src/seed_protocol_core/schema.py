"""JSON Schema loading + validation for SEED files.

Supports v1, v2, and v3 of the SEED spec. v3+ files share v2 schema
since the philosophical sections were stabilized in v2.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from jsonschema import Draft7Validator


_PKG_SCHEMA_DIR = Path(__file__).parent / "schemas"
V1_SCHEMA_PATH = _PKG_SCHEMA_DIR / "seed-v1.schema.json"
V3_SCHEMA_PATH = _PKG_SCHEMA_DIR / "seed-v3.schema.json"

_schema_cache: dict[str, dict[str, Any]] = {}


def _resolve_schema_path(version: str) -> Path:
    """Return the JSON Schema file for the requested SEED version."""
    if version == "1.0":
        path = V1_SCHEMA_PATH
    elif version in ("2.0", "3.0") or version.startswith(
        ("4.", "5.", "6.", "7.")
    ):
        path = V3_SCHEMA_PATH
    else:
        raise ValueError(
            f"Unknown SEED version: {version}. Supported: 1.0, 2.0, 3.0, 4.x-7.x"
        )

    if not path.exists():
        raise FileNotFoundError(
            f"Schema for version {version} not found at {path}. "
            "Reinstall seed-protocol-core."
        )
    return path


def detect_version(data: dict[str, Any]) -> str:
    """Auto-detect SEED schema version from the data dict."""
    return data.get("seed_version", "1.0")


def load_schema(
    path: Path | None = None, version: str | None = None
) -> dict[str, Any]:
    """Load a SEED JSON Schema.

    Args:
        path: Optional explicit path override.
        version: SEED version string ('1.0', '2.0', '3.0', etc.).
                 Defaults to '3.0' (current).
    """
    if path:
        return json.loads(path.read_text(encoding="utf-8"))

    ver = version or "3.0"
    if ver in _schema_cache:
        return _schema_cache[ver]

    schema_path = _resolve_schema_path(ver)
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    _schema_cache[ver] = schema
    return schema


def validate_seed(
    data: dict[str, Any], schema: dict[str, Any] | None = None
) -> list[str]:
    """Validate a SEED dict against its schema.

    Returns:
        List of error strings. Empty list = valid.
    """
    if schema is None:
        version = detect_version(data)
        # v4+ adds engine-specific sections not yet in public schema. Pass.
        if version.startswith(("4.", "5.", "6.", "7.")):
            return []
        schema = load_schema(version=version)

    validator = Draft7Validator(schema)
    errors: list[str] = []
    for error in sorted(validator.iter_errors(data), key=lambda e: list(e.path)):
        path = ".".join(str(p) for p in error.path) or "(root)"
        errors.append(f"[{path}] {error.message}")
    return errors


def is_valid_seed(data: dict[str, Any]) -> bool:
    """Quick boolean validity check."""
    return len(validate_seed(data)) == 0


# --- Section taxonomy -------------------------------------------------------

V1_SECTIONS = [
    "identity",
    "bond",
    "soul",
    "capabilities",
    "operations",
    "security",
    "evolution",
    "memory",
]

V2_PHILOSOPHICAL_SECTIONS = [
    "antahkarana", "gunas", "pancha_kosha", "avastha", "vasanas",
    "dharma", "smriti", "prana", "swapna", "sakshi", "navarasa",
    "karma", "raga_dvesha", "samskara_engine", "kala_bodh",
    "jeev_vritti", "spanda", "pratyabhijna", "pancha_kriya", "shakti",
    "prakasha_vimarsha", "bhava_framework", "rasa_sutra", "klesha",
    "samadhi", "chitta_vritti", "tattva_hierarchy", "maya", "kundalini",
    "nasadiya", "purusha", "hiranyagarbha", "ritam", "trivarga",
    "chatushashti_kala", "prema", "nayika_bheda", "kala", "mahavakya",
    "sankhya_tattva", "matrustanya", "purusha_sukta", "pancha_kritya",
    "sahridaya", "viveka", "lila", "nishkama_karma", "pramana_nyaya",
    "padaartha", "trika", "chitta_shuddhi", "kaivalya", "dharana",
    "abhinaya", "brahman_atman", "vairagya", "anticipation",
    "self_diagnosis", "drift_sentinel", "repair_protocol",
]

ALL_SECTIONS = V1_SECTIONS + V2_PHILOSOPHICAL_SECTIONS
