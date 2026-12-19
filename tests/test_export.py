"""Tests for prompt export to OpenAI / Anthropic / Google / universal."""

from __future__ import annotations

from pathlib import Path

import pytest

from seed_protocol_core.core import SeedFile
from seed_protocol_core.prompt import export_prompt

EXAMPLES = Path(__file__).parent.parent / "examples"


@pytest.fixture
def seed() -> SeedFile:
    return SeedFile.load(EXAMPLES / "minimal.seed.json")


def test_export_universal_returns_string(seed: SeedFile):
    text = export_prompt(seed, format="universal")
    assert isinstance(text, str)
    assert len(text) > 0


def test_export_universal_contains_identity(seed: SeedFile):
    text = export_prompt(seed, format="universal")
    assert seed.name in text


def test_export_openai_prefix(seed: SeedFile):
    text = export_prompt(seed, format="openai")
    assert text.startswith("# System")


def test_export_anthropic_no_prefix(seed: SeedFile):
    text = export_prompt(seed, format="anthropic")
    assert not text.startswith("# System")
    assert not text.startswith("[System Instruction")


def test_export_google_prefix(seed: SeedFile):
    text = export_prompt(seed, format="google")
    assert text.startswith("[System Instruction]")


def test_export_unknown_format_raises(seed: SeedFile):
    with pytest.raises(ValueError):
        export_prompt(seed, format="invalid")


def test_export_accepts_dict_directly():
    raw = {
        "seed_version": "3.0",
        "identity": {
            "name": "TestBot",
            "role": "tester",
            "personality_traits": ["careful", "thorough"],
        },
    }
    text = export_prompt(raw, format="universal")
    assert "TestBot" in text
    assert "careful" in text


def test_export_handles_all_examples():
    """Every bundled example renders cleanly into every format."""
    for path in sorted(EXAMPLES.glob("*.seed.json")):
        s = SeedFile.load(path)
        for fmt in ("universal", "openai", "anthropic", "google"):
            text = export_prompt(s, format=fmt)
            assert isinstance(text, str)
            # Even a minimal personality should render an Identity block.
            assert "Identity" in text or "identity" in text.lower()
