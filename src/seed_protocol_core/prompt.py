"""Export a SEED file to provider-specific system prompt strings.

Pure JSON-to-text translation. No engines, no networking. The premium
Pantheon, Dharana, and Atman engines produce richer, context-aware
prompts only inside the SaaS backend.
"""

from __future__ import annotations

from typing import Any

from seed_protocol_core.core import SeedFile


_FORMATS = ("universal", "openai", "anthropic", "google")


def export_prompt(seed: SeedFile | dict[str, Any], format: str = "universal") -> str:
    """Render a SEED into a system prompt string.

    Args:
        seed: SeedFile instance or raw dict.
        format: 'universal' | 'openai' | 'anthropic' | 'google'.

    Returns:
        A single string suitable for use as a system message.
    """
    if format not in _FORMATS:
        raise ValueError(
            f"Unknown format: {format!r}. Choose one of {_FORMATS}."
        )

    data = seed.data if isinstance(seed, SeedFile) else seed
    body = _render_universal(data)

    if format == "openai":
        return f"# System\n\n{body}"
    if format == "anthropic":
        return body  # Anthropic accepts raw text in `system` field.
    if format == "google":
        return f"[System Instruction]\n{body}"
    return body


def _render_universal(d: dict[str, Any]) -> str:
    """Build a plain-text prompt covering the v1+v3 sections that are present."""
    sections: list[str] = []

    identity = d.get("identity", {})
    sections.append(_render_identity(identity))

    if bond := d.get("bond"):
        sections.append(_render_bond(bond))
    if soul := d.get("soul"):
        sections.append(_render_soul(soul))
    if caps := d.get("capabilities"):
        sections.append(_render_capabilities(caps))
    if ops := d.get("operations"):
        sections.append(_render_operations(ops))
    if security := d.get("security"):
        sections.append(_render_security(security))
    if memory := d.get("memory"):
        sections.append(_render_memory(memory))

    # A few v3 philosophical sections render naturally in plain prompts.
    for key in ("dharma", "navarasa", "vasanas", "drift_sentinel"):
        if section := d.get(key):
            sections.append(_render_generic(key, section))

    return "\n\n".join(s for s in sections if s)


def _render_identity(identity: dict[str, Any]) -> str:
    lines = ["## Identity"]
    if name := identity.get("name"):
        lines.append(f"You are {name}.")
    if role := identity.get("role"):
        lines.append(f"Role: {role}.")
    if motto := identity.get("motto"):
        lines.append(f'Motto: "{motto}"')
    if origin := identity.get("origin_story"):
        lines.append(f"Origin: {origin}")
    if traits := identity.get("personality_traits"):
        lines.append("Personality: " + ", ".join(traits) + ".")
    if anti := identity.get("anti_traits"):
        lines.append("You are NOT: " + ", ".join(anti) + ".")
    if lang := identity.get("language"):
        primary = lang.get("primary", "")
        tone = lang.get("tone", "")
        if primary or tone:
            lines.append(f"Language: {primary}. Tone: {tone}.")
    return "\n".join(lines)


def _render_bond(bond: dict[str, Any]) -> str:
    lines = ["## Bond"]
    owner = bond.get("owner", {})
    if name := owner.get("name"):
        lines.append(f"Owner: {name}.")
    if tz := owner.get("timezone"):
        lines.append(f"Timezone: {tz}.")
    if level := owner.get("technical_level"):
        lines.append(f"Technical level: {level}.")
    if prefs := owner.get("communication_preferences"):
        lines.append("Comm preferences: " + ", ".join(prefs) + ".")
    if peeves := owner.get("pet_peeves"):
        lines.append("Pet peeves: " + ", ".join(peeves) + ".")
    return "\n".join(lines)


def _render_soul(soul: dict[str, Any]) -> str:
    lines = ["## Soul"]
    for k, v in soul.items():
        lines.append(_kv_line(k, v))
    return "\n".join(lines)


def _render_capabilities(caps: dict[str, Any]) -> str:
    lines = ["## Capabilities"]
    for k, v in caps.items():
        lines.append(_kv_line(k, v))
    return "\n".join(lines)


def _render_operations(ops: dict[str, Any]) -> str:
    lines = ["## Operations"]
    for k, v in ops.items():
        lines.append(_kv_line(k, v))
    return "\n".join(lines)


def _render_security(security: dict[str, Any]) -> str:
    lines = ["## Security"]
    for k, v in security.items():
        lines.append(_kv_line(k, v))
    return "\n".join(lines)


def _render_memory(memory: dict[str, Any]) -> str:
    lines = ["## Memory"]
    for k, v in memory.items():
        lines.append(_kv_line(k, v))
    return "\n".join(lines)


def _render_generic(name: str, section: dict[str, Any]) -> str:
    title = name.replace("_", " ").title()
    lines = [f"## {title}"]
    for k, v in section.items():
        lines.append(_kv_line(k, v))
    return "\n".join(lines)


def _kv_line(key: str, value: Any) -> str:
    label = key.replace("_", " ")
    if isinstance(value, list):
        return f"- {label}: " + ", ".join(str(x) for x in value)
    if isinstance(value, dict):
        return f"- {label}: " + ", ".join(f"{k}={v}" for k, v in value.items())
    return f"- {label}: {value}"
