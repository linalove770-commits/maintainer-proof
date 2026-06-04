"""Render Markdown reports from repository evidence using Jinja2."""

from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path

from jinja2 import Environment, FileSystemLoader

from .health import calculate_health_score
from .models import HealthScore, RepoEvidence

TEMPLATE_DIR = Path(__file__).parent / "templates"

REPORTS: dict[str, str] = {
    "OSS_EVIDENCE.md": "oss_evidence.md.j2",
    "APPLICATION_DRAFT.md": "application_draft.md.j2",
    "REPO_HEALTH.md": "repo_health.md.j2",
}


def _version() -> str:
    from . import __version__

    return __version__


def _env() -> Environment:
    return Environment(
        loader=FileSystemLoader(str(TEMPLATE_DIR)),
        autoescape=False,  # output is Markdown, not HTML
        trim_blocks=True,
        lstrip_blocks=True,
        keep_trailing_newline=True,
    )


def render_report(name: str, evidence: RepoEvidence, health: HealthScore) -> str:
    """Render a single report by its output filename."""
    template = _env().get_template(REPORTS[name])
    return template.render(
        evidence=evidence,
        health=health,
        generated_at=datetime.now(UTC).strftime("%Y-%m-%d"),
        tool_version=_version(),
    )


def render_all(
    evidence: RepoEvidence,
    output_dir: Path,
    *,
    health: HealthScore | None = None,
) -> dict[str, Path]:
    """Render all reports into ``output_dir`` and return the written paths."""
    health = health or calculate_health_score(evidence)
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    written: dict[str, Path] = {}
    for name in REPORTS:
        content = render_report(name, evidence, health)
        path = output_dir / name
        path.write_text(content, encoding="utf-8")
        written[name] = path
    return written
