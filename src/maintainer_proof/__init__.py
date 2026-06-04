"""maintainer-proof — generate OSS evidence packs from GitHub repositories."""

__version__ = "0.1.0"

from .github import (
    GitHubClient,
    GitHubError,
    RateLimitError,
    RepoNotFoundError,
    parse_repo_ref,
)
from .health import calculate_health_score
from .models import (
    HealthFactor,
    HealthScore,
    RepoEvidence,
    RepoRef,
    build_payload,
)
from .render import render_all, render_report

__all__ = [
    "__version__",
    "GitHubClient",
    "GitHubError",
    "RateLimitError",
    "RepoNotFoundError",
    "parse_repo_ref",
    "calculate_health_score",
    "HealthFactor",
    "HealthScore",
    "RepoEvidence",
    "RepoRef",
    "build_payload",
    "render_all",
    "render_report",
]
