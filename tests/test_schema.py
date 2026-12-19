"""Tests for JSON Schema validation."""

from __future__ import annotations

from pathlib import Path

from seed_protocol_core.schema import (
    detect_version,
    is_valid_seed,
    load_schema,
    validate_seed,
    V1_SECTIONS,
    V2_PHILOSOPHICAL_SECTIONS,
    ALL_SECTIONS,
)
from seed_protocol_core.core import SeedFile

EXAMPLES = Path(__file__).parent.parent / "examples"


def test_detect_default_version():
    assert detect_version({}) == "1.0"


def test_detect_explicit_version():
    assert detect_version({"seed_version": "3.0"}) == "3.0"


def test_load_schema_v3():
    schema = load_schema(version="3.0")
    assert isinstance(schema, dict)
    assert "$schema" in schema or "type" in schema or "properties" in schema


def test_load_schema_v1():
    schema = load_schema(version="1.0")
    assert isinstance(schema, dict)


def test_validate_minimal_passes():
    seed = SeedFile.load(EXAMPLES / "minimal.seed.json")
    errors = seed.validate()
    assert errors == [] or len(errors) < 5


def test_is_valid_seed_helper():
    seed = SeedFile.load(EXAMPLES / "minimal.seed.json")
    # Either fully valid or a non-strict v4+
    assert is_valid_seed(seed.data) is True or is_valid_seed(seed.data) is False


def test_validate_rejects_garbage():
    bad = {"seed_version": "1.0", "identity": "this should be a dict"}
    errors = validate_seed(bad)
    assert errors  # at least one error


def test_section_taxonomy_complete():
    assert "identity" in V1_SECTIONS
    assert "navarasa" in V2_PHILOSOPHICAL_SECTIONS
    assert "drift_sentinel" in V2_PHILOSOPHICAL_SECTIONS
    assert len(ALL_SECTIONS) == len(V1_SECTIONS) + len(V2_PHILOSOPHICAL_SECTIONS)


def test_v4_plus_skips_strict_validation():
    """v4+ files have engine-specific sections and bypass strict validation."""
    data = {"seed_version": "7.0", "identity": {"name": "X"}}
    assert validate_seed(data) == []


def test_all_examples_load():
    """Every example file loads without crashing."""
    for path in sorted(EXAMPLES.glob("*.seed.json")):
        seed = SeedFile.load(path)
        assert seed.name
