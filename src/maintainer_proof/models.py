"""Data models for maintainer-proof."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Any


def _days_since(iso: str | None) -> int | None:
    """Return whole days between an ISO 8601 timestamp and now (UTC)."""
    if not iso:
        return None
    try:
        dt = datetime.fromisoformat(iso.replace("Z", "+00:00"))
    except ValueError:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=UTC)
    return (datetime.now(UTC) - dt).days


@dataclass(frozen=True)
class RepoRef:
    """A reference to a GitHub repository."""

    owner: str
    name: str

    @property
    def slug(self) -> str:
        return f"{self.owner}/{self.name}"

    def __str__(self) -> str:
        return self.slug


@dataclass
class RepoEvidence:
    """Public repository signals collected from the GitHub API."""

    ref: RepoRef
    description: str | None = None
    html_url: str | None = None
    homepage: str | None = None
    stars: int = 0
    forks: int = 0
    watchers: int = 0
    open_issues: int = 0
    license_name: str | None = None
    license_spdx: str | None = None
    topics: list[str] = field(default_factory=list)
    default_branch: str | None = None
    created_at: str | None = None
    updated_at: str | None = None
    pushed_at: str | None = None
    latest_release: str | None = None
    latest_release_url: str | None = None
    contributors_count: int | None = None
    has_readme: bool = False
    has_ci: bool = False
    archived: bool = False
    language: str | None = None

    @property
    def days_since_push(self) -> int | None:
        return _days_since(self.pushed_at)

    @property
    def age_days(self) -> int | None:
        return _days_since(self.created_at)


@dataclass
class HealthFactor:
    """One transparent factor contributing to the health score."""

    key: str
    label: str
    points: int
    awarded: bool
    detail: str = ""

    @property
    def earned(self) -> int:
        return self.points if self.awarded else 0


@dataclass
class HealthScore:
    """A transparent, heuristic health score made of weighted factors."""

    factors: list[HealthFactor]

    @property
    def total(self) -> int:
        return sum(f.earned for f in self.factors)

    @property
    def max_total(self) -> int:
        return sum(f.points for f in self.factors)

    @property
    def percent(self) -> int:
        if self.max_total == 0:
            return 0
        return round(100 * self.total / self.max_total)

    @property
    def grade(self) -> str:
        p = self.percent
        if p >= 85:
            return "A"
        if p >= 70:
            return "B"
        if p >= 50:
            return "C"
        if p >= 30:
            return "D"
        return "E"


def build_payload(evidence: RepoEvidence, health: HealthScore, version: str) -> dict[str, Any]:
    """Build the JSON-serialisable payload written with ``--json``."""
    return {
        "tool": "maintainer-proof",
        "version": version,
        "generated_at": datetime.now(UTC).isoformat(),
        "repo": {
            "owner": evidence.ref.owner,
            "name": evidence.ref.name,
            "slug": evidence.ref.slug,
            "description": evidence.description,
            "html_url": evidence.html_url,
            "homepage": evidence.homepage,
            "language": evidence.language,
            "stars": evidence.stars,
            "forks": evidence.forks,
            "watchers": evidence.watchers,
            "open_issues": evidence.open_issues,
            "license_name": evidence.license_name,
            "license_spdx": evidence.license_spdx,
            "topics": evidence.topics,
            "default_branch": evidence.default_branch,
            "created_at": evidence.created_at,
            "updated_at": evidence.updated_at,
            "pushed_at": evidence.pushed_at,
            "days_since_push": evidence.days_since_push,
            "latest_release": evidence.latest_release,
            "latest_release_url": evidence.latest_release_url,
            "contributors_count": evidence.contributors_count,
            "has_readme": evidence.has_readme,
            "has_ci": evidence.has_ci,
            "archived": evidence.archived,
        },
        "health": {
            "total": health.total,
            "max": health.max_total,
            "percent": health.percent,
            "grade": health.grade,
            "factors": [
                {
                    "key": f.key,
                    "label": f.label,
                    "points": f.points,
                    "awarded": f.awarded,
                    "earned": f.earned,
                    "detail": f.detail,
                }
                for f in health.factors
            ],
        },
    }
