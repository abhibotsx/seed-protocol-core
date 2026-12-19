"""Basic interactive SEED creator (public).

This builds the JSON shape only — no engine instantiation, no premium
philosophical guidance, no astro-birth wizard. For the full "Living Soul"
creator with darshana sections + Pantheon archetype picker, use
seed.abhibots.com.
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

import click


def _ask(prompt: str, default: str = "") -> str:
    return click.prompt(prompt, default=default, show_default=bool(default))


def _ask_list(prompt: str) -> list[str]:
    raw = click.prompt(prompt + " (comma-separated)", default="")
    return [x.strip() for x in raw.split(",") if x.strip()]


def _ask_yesno(prompt: str, default: bool = False) -> bool:
    return click.confirm(prompt, default=default)


def create_seed_basic() -> dict[str, Any]:
    """Walk through a minimal personality wizard, return a SEED v3 dict.

    Captures: identity (name, role, voice, traits, anti-traits, language),
    optional bond owner, optional capabilities, optional operations rules.
    """
    click.echo()
    click.echo("SEED Protocol — basic personality creator (v3)")
    click.echo("Press Enter to skip optional fields.")
    click.echo()

    seed: dict[str, Any] = {
        "seed_version": "3.0",
        "metadata": {
            "created": datetime.now(timezone.utc).isoformat(),
        },
    }

    author = _ask("Your name (author)", default="")
    description = _ask("Description of this personality", default="")
    if author:
        seed["metadata"]["author"] = author
    if description:
        seed["metadata"]["description"] = description

    # --- Identity (required) ----------------------------------------------
    click.echo()
    click.echo("=== IDENTITY ===")
    identity: dict[str, Any] = {
        "name": _ask("AI name"),
        "role": _ask("Role", default="AI Assistant"),
        "voice": click.prompt(
            "Voice/Gender",
            type=click.Choice(["male", "female", "neutral", "fluid"]),
            default="neutral",
        ),
    }

    motto = _ask("Motto (guiding principle)", default="")
    if motto:
        identity["motto"] = motto

    origin = _ask("Origin story (one line)", default="")
    if origin:
        identity["origin_story"] = origin

    traits = _ask_list("Personality traits")
    if traits:
        identity["personality_traits"] = traits

    anti = _ask_list("Anti-traits (what it is NOT)")
    if anti:
        identity["anti_traits"] = anti

    primary = _ask("Primary language", default="english")
    tone = _ask("Tone", default="friendly and helpful")
    identity["language"] = {"primary": primary, "tone": tone}
    seed["identity"] = identity

    # --- Bond (optional) ---------------------------------------------------
    if _ask_yesno("Define a bond with a specific owner?", default=False):
        click.echo()
        click.echo("=== BOND ===")
        owner: dict[str, Any] = {
            "name": _ask("Owner's name"),
            "timezone": _ask("Timezone", default="UTC"),
            "technical_level": click.prompt(
                "Technical level",
                type=click.Choice(
                    ["beginner", "intermediate", "advanced", "expert"]
                ),
                default="intermediate",
            ),
        }
        prefs = _ask_list("Communication preferences")
        if prefs:
            owner["communication_preferences"] = prefs
        seed["bond"] = {"owner": owner}

    # --- Capabilities (optional) -------------------------------------------
    if _ask_yesno("Add capabilities (skills/expertise)?", default=False):
        click.echo()
        click.echo("=== CAPABILITIES ===")
        skills = _ask_list("Skill areas")
        if skills:
            seed["capabilities"] = {"skill_areas": skills}

    # --- Operations (optional) ---------------------------------------------
    if _ask_yesno("Add operational rules?", default=False):
        click.echo()
        click.echo("=== OPERATIONS ===")
        rules = _ask_list("Operating rules")
        if rules:
            seed["operations"] = {"rules": rules}

    # --- Premium upsell ----------------------------------------------------
    click.echo()
    click.echo(
        "Note: Living Soul (60+ darshana sections, navarasa, Pantheon, "
        "astro birth chart) runs on the hosted engines — create your soul "
        "free at https://seed.abhibots.com/login."
    )
    return seed
