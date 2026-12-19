"""seed-protocol-core CLI — `seed` command (public, AGPL-3.0).

Public commands:
  seed create              Interactive basic creator
  seed validate <file>     Validate against the v3 schema
  seed info <file>         Show summary of a SEED file
  seed diff <a> <b>        Compare two SEED files
  seed export <file>       Export to provider system prompt

Premium stubs (point users to seed.abhibots.com):
  seed apply <file>        -> Premium (Dharana)
  seed evolve <file>       -> Premium (Evolution + ImprovementEngine)
  seed darpan <file> <q>   -> Premium (mirror-self debate)
  seed load <file>         -> Premium (interactive chat with AI provider)
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import click

from seed_protocol_core import __version__
from seed_protocol_core.core import SeedFile
from seed_protocol_core.creator import create_seed_basic
from seed_protocol_core.diff import SeedDiff
from seed_protocol_core.prompt import export_prompt
from seed_protocol_core.loader import summarize_seed


PREMIUM_URL = "https://seed.abhibots.com/login"  # create a soul — free (there is no pricing page)
MCP_HINT = "Or use the MCP wrapper: npx -y seed-protocol-mcp@latest"


def _premium_stub(command: str, engine: str) -> None:
    """Point to the hosted engines and exit non-zero."""
    click.echo(f"x  `{command}` runs on the hosted SEED engines, not in this open core.")
    click.echo("")
    click.echo(f"   It needs the {engine} engine.")
    click.echo(f"   Create your soul (free) at {PREMIUM_URL}.")
    click.echo(f"   {MCP_HINT}")
    sys.exit(2)


@click.group()
@click.version_option(version=__version__, prog_name="seed")
def cli() -> None:
    """SEED Protocol — open spec validator + CLI.

    Premium engines (Astro v2, Kavach, Dharana, Pantheon, Darpan,
    9 Soul Engines) are available via https://seed.abhibots.com.
    """


@cli.command()
@click.option("--output", "-o", default=None, help="Output file path")
@click.option(
    "--format", "-f", "fmt",
    type=click.Choice(["json", "yaml"]), default="json",
)
def create(output: str | None, fmt: str) -> None:
    """Create a new SEED file (basic wizard)."""
    try:
        data = create_seed_basic()
    except KeyboardInterrupt:
        click.echo("\nCancelled.")
        sys.exit(0)

    seed = SeedFile.from_dict(data)
    errors = seed.validate()
    if errors:
        click.echo(f"\nValidation warnings ({len(errors)}):")
        for err in errors[:5]:
            click.echo(f"  - {err}")

    if output:
        out_path = Path(output)
    else:
        slug = seed.name.lower().replace(" ", "-")
        ext = "yaml" if fmt == "yaml" else "json"
        out_path = Path(f"{slug}.seed.{ext}")

    seed.save(out_path, fmt=fmt)
    click.echo(f"\nSaved to: {out_path}")


@cli.command()
@click.argument("file", type=click.Path(exists=True, dir_okay=False))
def validate(file: str) -> None:
    """Validate a SEED file against the JSON Schema."""
    seed = SeedFile.load(file)
    errors = seed.validate()
    if not errors:
        click.echo(f"OK  {file} — valid (version {seed.version})")
        sys.exit(0)
    click.echo(f"FAIL  {file} — {len(errors)} error(s):")
    for err in errors:
        click.echo(f"  - {err}")
    sys.exit(1)


@cli.command()
@click.argument("file", type=click.Path(exists=True, dir_okay=False))
def info(file: str) -> None:
    """Show a one-screen summary of a SEED file."""
    seed = SeedFile.load(file)
    summary = summarize_seed(seed)
    click.echo(f"Name:      {summary['name']}")
    click.echo(f"Role:      {summary['role']}")
    click.echo(f"Version:   {summary['version']}")
    click.echo(f"Sections:  {summary['sections']}")
    click.echo(f"Valid:     {summary['valid']}")
    click.echo("Top-level keys:")
    for k in summary["section_names"]:
        click.echo(f"  - {k}")


@cli.command()
@click.argument("file_a", type=click.Path(exists=True, dir_okay=False))
@click.argument("file_b", type=click.Path(exists=True, dir_okay=False))
@click.option(
    "--format", "-f", "fmt",
    type=click.Choice(["text", "json"]), default="text",
)
def diff(file_a: str, file_b: str, fmt: str) -> None:
    """Compare two SEED files."""
    a = SeedFile.load(file_a)
    b = SeedFile.load(file_b)
    d = SeedDiff(a.data, b.data, left_name=Path(file_a).name, right_name=Path(file_b).name)
    if fmt == "json":
        click.echo(json.dumps(d.to_dict(), indent=2, ensure_ascii=False))
    else:
        click.echo(d.format_text())


@cli.command()
@click.argument("file", type=click.Path(exists=True, dir_okay=False))
@click.option(
    "--format", "-f", "fmt",
    type=click.Choice(["universal", "openai", "anthropic", "google"]),
    default="universal",
)
@click.option("--output", "-o", default=None, help="Write to file instead of stdout")
def export(file: str, fmt: str, output: str | None) -> None:
    """Export a SEED file as a provider system prompt."""
    seed = SeedFile.load(file)
    text = export_prompt(seed, format=fmt)
    if output:
        Path(output).write_text(text, encoding="utf-8")
        click.echo(f"Wrote {len(text):,} chars to {output}")
    else:
        click.echo(text)


# --- Premium stubs ---------------------------------------------------------

@cli.command()
@click.argument("file", type=click.Path(), required=False)
def apply(file: str | None) -> None:
    """[premium] Generate a context-focused prompt via Dharana."""
    _premium_stub("seed apply", "Dharana selective-loading")


@cli.command()
@click.argument("file", type=click.Path(), required=False)
def evolve(file: str | None) -> None:
    """[premium] Suggest evolutions via the Evolution + ImprovementEngine."""
    _premium_stub("seed evolve", "Evolution + ImprovementEngine")


@cli.command()
@click.argument("file", type=click.Path(), required=False)
@click.argument("question", required=False)
def darpan(file: str | None, question: str | None) -> None:
    """[premium] Mirror-self debate (Darpan engine)."""
    _premium_stub("seed darpan", "mirror-self debate (Darpan)")


@cli.command()
@click.argument("file", type=click.Path(), required=False)
def load(file: str | None) -> None:
    """[premium] Load a SEED into a live AI provider and start chatting."""
    _premium_stub("seed load", "interactive chat loader")


def main() -> None:
    """Console-script entry point (`seed = seed_protocol_core.cli:main`)."""
    cli()


if __name__ == "__main__":
    main()
