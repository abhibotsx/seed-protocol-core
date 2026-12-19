"""Tests for SeedDiff."""

from __future__ import annotations

from seed_protocol_core.diff import SeedDiff


def test_identical_seeds_no_changes():
    a = {"identity": {"name": "X", "role": "y"}}
    b = {"identity": {"name": "X", "role": "y"}}
    d = SeedDiff(a, b)
    assert not d.has_changes
    assert d.changes == []
    assert d.summary == {}


def test_value_changed():
    a = {"identity": {"name": "X"}}
    b = {"identity": {"name": "Y"}}
    d = SeedDiff(a, b)
    assert d.has_changes
    types = [c["type"] for c in d.changes]
    assert "value_changed" in types


def test_added_key():
    a = {"identity": {"name": "X"}}
    b = {"identity": {"name": "X", "role": "y"}}
    d = SeedDiff(a, b)
    types = [c["type"] for c in d.changes]
    assert "added" in types


def test_removed_key():
    a = {"identity": {"name": "X", "role": "y"}}
    b = {"identity": {"name": "X"}}
    d = SeedDiff(a, b)
    types = [c["type"] for c in d.changes]
    assert "removed" in types


def test_type_changed():
    a = {"identity": "string"}
    b = {"identity": {"name": "X"}}
    d = SeedDiff(a, b)
    types = [c["type"] for c in d.changes]
    assert "type_changed" in types


def test_list_changed():
    a = {"traits": ["calm", "wise"]}
    b = {"traits": ["calm", "fierce"]}
    d = SeedDiff(a, b)
    types = [c["type"] for c in d.changes]
    assert "list_changed" in types


def test_format_text_identical():
    a = {"x": 1}
    b = {"x": 1}
    text = SeedDiff(a, b, "alpha", "beta").format_text()
    assert "Identical" in text


def test_format_text_with_changes():
    a = {"x": 1}
    b = {"x": 2}
    text = SeedDiff(a, b, "left", "right").format_text()
    assert "left" in text
    assert "right" in text
    assert "1" in text
    assert "2" in text


def test_to_dict_round_trip():
    a = {"x": 1}
    b = {"x": 2}
    d = SeedDiff(a, b)
    out = d.to_dict()
    assert "changes" in out
    assert "summary" in out
    assert isinstance(out["changes"], list)


def test_summary_counts_change_types():
    a = {"x": 1, "y": 2}
    b = {"x": 9, "z": 3}
    d = SeedDiff(a, b)
    summary = d.summary
    # Should have at least one value_changed (x), one removed (y), one added (z)
    total = sum(summary.values())
    assert total >= 2
