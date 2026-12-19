"""Tests for SeedFile load/save round-trip + section access."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from seed_protocol_core.core import SeedFile

EXAMPLES = Path(__file__).parent.parent / "examples"


def test_load_minimal():
    """Loading the bundled minimal example returns a SeedFile."""
    seed = SeedFile.load(EXAMPLES / "minimal.seed.json")
    assert isinstance(seed, SeedFile)
    assert seed.name != "Unknown"
    assert seed.version


def test_round_trip_json(tmp_path: Path):
    """Save -> load -> compare preserves the data."""
    src = SeedFile.load(EXAMPLES / "minimal.seed.json")
    out = tmp_path / "round.seed.json"
    src.save(out, fmt="json")
    assert out.exists()

    loaded = SeedFile.load(out)
    # Drop metadata.updated — it gets set on every save and will differ.
    src.data.get("metadata", {}).pop("updated", None)
    loaded.data.get("metadata", {}).pop("updated", None)
    assert loaded.data == src.data


def test_round_trip_yaml(tmp_path: Path):
    src = SeedFile.load(EXAMPLES / "minimal.seed.json")
    out = tmp_path / "round.seed.yaml"
    src.save(out, fmt="yaml")
    assert out.exists()

    loaded = SeedFile.load(out)
    src.data.get("metadata", {}).pop("updated", None)
    loaded.data.get("metadata", {}).pop("updated", None)
    assert loaded.data == src.data


def test_from_dict():
    raw = {
        "seed_version": "3.0",
        "identity": {"name": "Test", "role": "tester"},
    }
    seed = SeedFile.from_dict(raw)
    assert seed.name == "Test"
    assert seed.role == "tester"


def test_get_set_section():
    seed = SeedFile.from_dict({"seed_version": "3.0", "identity": {"name": "X"}})
    assert seed.get_section("identity")["name"] == "X"
    seed.set_section("capabilities", {"skill_areas": ["python"]})
    assert seed.get_section("capabilities")["skill_areas"] == ["python"]


def test_repr():
    seed = SeedFile.from_dict(
        {"seed_version": "3.0", "identity": {"name": "Avni", "role": "twin"}}
    )
    text = repr(seed)
    assert "Avni" in text
    assert "twin" in text


def test_load_missing_file_raises():
    with pytest.raises(FileNotFoundError):
        SeedFile.load("/tmp/this-does-not-exist.seed.json")


def test_load_non_object_raises(tmp_path: Path):
    bad = tmp_path / "bad.seed.json"
    bad.write_text(json.dumps([1, 2, 3]))
    with pytest.raises(ValueError):
        SeedFile.load(bad)


def test_merge_overlay():
    a = SeedFile.from_dict(
        {"seed_version": "3.0", "identity": {"name": "A", "role": "x"}}
    )
    b = SeedFile.from_dict(
        {"seed_version": "3.0", "identity": {"name": "B"}}
    )
    merged = a.merge(b, strategy="overlay")
    # Overlay = b wins on conflict, but a.role still survives.
    assert merged.data["identity"]["name"] == "B"
    assert merged.data["identity"]["role"] == "x"


def test_merge_preserve():
    a = SeedFile.from_dict(
        {"seed_version": "3.0", "identity": {"name": "A"}}
    )
    b = SeedFile.from_dict(
        {"seed_version": "3.0", "identity": {"name": "B"}}
    )
    merged = a.merge(b, strategy="preserve")
    assert merged.data["identity"]["name"] == "A"


def test_save_creates_parent_dirs(tmp_path: Path):
    seed = SeedFile.from_dict(
        {"seed_version": "3.0", "identity": {"name": "X"}}
    )
    nested = tmp_path / "a" / "b" / "c" / "x.seed.json"
    seed.save(nested)
    assert nested.exists()
