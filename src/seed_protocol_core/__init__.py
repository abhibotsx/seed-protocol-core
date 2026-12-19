"""SEED Protocol Core — Open schema validator + CLI for the .seed.json format.

Public, AGPL-3.0 licensed. Use this to:
  - Create a SEED file (basic wizard)
  - Validate a SEED file against the v3 JSON Schema
  - Diff two SEED files
  - Export a SEED to OpenAI / Anthropic / Google prompt strings

Premium engines (Astro v2, Kavach armor, Dharana, Pantheon, Darpan,
9 Soul Engines, Smriti, GraphMemory, Evolution, auto-learning) are
proprietary and run only inside seed.abhibots.com SaaS.

Site:      https://seed.abhibots.com
SaaS:      https://seed.abhibots.com (free — create a soul at /login)
MCP:       npx -y seed-protocol-mcp@latest
"""

from __future__ import annotations

__version__ = "0.1.1"
__author__ = "Abhiraj Singh"
__license__ = "AGPL-3.0-or-later"

from seed_protocol_core.core import SeedFile
from seed_protocol_core.schema import (
    validate_seed,
    load_schema,
    detect_version,
    is_valid_seed,
    V1_SECTIONS,
    V2_PHILOSOPHICAL_SECTIONS,
    ALL_SECTIONS,
)
from seed_protocol_core.diff import SeedDiff
from seed_protocol_core.prompt import export_prompt

__all__ = [
    "__version__",
    "SeedFile",
    "SeedDiff",
    "validate_seed",
    "load_schema",
    "detect_version",
    "is_valid_seed",
    "export_prompt",
    "V1_SECTIONS",
    "V2_PHILOSOPHICAL_SECTIONS",
    "ALL_SECTIONS",
]
