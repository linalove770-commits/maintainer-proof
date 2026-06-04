"""Command-line interface for maintainer-proof."""

from __future__ import annotations

import json
from pathlib import Path

import typer
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from . import __version__
from .github import GitHubClient, GitHubError, parse_repo_ref
from .health import calculate_health_score
from .models import HealthScore, RepoEvidence, build_payload
from .render import render_all

app = typer.Typer(
    add_completion=False,
    help="Generate an OSS evidence pack from a public GitHub repository.",
)
console = Console()
err_console = Console(stderr=True)


def _version_callback(value: bool) -> None:
    if value:
        console.print(f"maintainer-proof {__version__}")
        raise typer.Exit()


@app.command()
def main(
    repo: str = typer.Argument(..., help="GitHub repo URL or OWNER/REPO"),
    out: Path = typer.Option(
        Path("maintainer-proof-output"), "--out", "-o", help="Output directory"
    ),
    json_output: bool = typer.Option(False, "--json", help="Also write maintainer-proof.json"),
    token: str | None = typer.Option(
        None, "--token", help="GitHub token (or set GITHUB_TOKEN)", envvar="GITHUB_TOKEN"
    ),
    version: bool | None = typer.Option(
        None,
        "--version",
        callback=_version_callback,
        is_eager=True,
        help="Show version and exit",
    ),
) -> None:
    """Scan a public GitHub repository and generate an OSS evidence pack."""
    try:
        ref = parse_repo_ref(repo)
    except ValueError as exc:
        err_console.print(f"[red]Error:[/red] {exc}")
        raise typer.Exit(code=2) from exc

    console.print(f"Scanning [bold]{ref.slug}[/bold] ...")
    try:
        with GitHubClient(token=token) as client:
            evidence = client.fetch_evidence(ref)
    except GitHubError as exc:
        err_console.print(f"[red]Error:[/red] {exc}")
        raise typer.Exit(code=1) from exc

    health = calculate_health_score(evidence)
    written = render_all(evidence, out, health=health)

    if json_output:
        payload = build_payload(evidence, health, __version__)
        json_path = Path(out) / "maintainer-proof.json"
        json_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
        written["maintainer-proof.json"] = json_path

    _print_summary(evidence, health, written)


def _print_summary(evidence: RepoEvidence, health: HealthScore, written: dict[str, Path]) -> None:
    table = Table(title=f"maintainer-proof - {evidence.ref.slug}", header_style="bold")
    table.add_column("Signal")
    table.add_column("Value")
    table.add_row("Stars", str(evidence.stars))
    table.add_row("Forks", str(evidence.forks))
    table.add_row("License", evidence.license_spdx or evidence.license_name or "-")
    table.add_row("Latest release", evidence.latest_release or "-")
    table.add_row(
        "Contributors",
        str(evidence.contributors_count) if evidence.contributors_count is not None else "-",
    )
    days = evidence.days_since_push
    table.add_row("Last push", f"{days} days ago" if days is not None else "-")
    table.add_row("Health", f"{health.total}/{health.max_total} (grade {health.grade})")
    console.print(table)

    files = "\n".join(f"  {path}" for path in written.values())
    console.print(Panel.fit(files, title="Generated files", border_style="green"))


def run() -> None:
    app()


if __name__ == "__main__":
    run()
