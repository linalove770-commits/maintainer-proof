"""Shared pytest fixtures."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pytest

from maintainer_proof.models import RepoEvidence, RepoRef


@pytest.fixture
def sample_evidence() -> RepoEvidence:
    """A fully-populated evidence object that scores 100/100."""
    now = datetime.now(UTC)
    recent = (now - timedelta(days=10)).isoformat()
    created = (now - timedelta(days=800)).isoformat()
    return RepoEvidence(
        ref=RepoRef("example", "example-project"),
        description="An open-source tool for example workflows.",
        html_url="https://github.com/example/example-project",
        homepage="https://example.dev",
        stars=128,
        forks=14,
        watchers=20,
        open_issues=7,
        license_name="MIT License",
        license_spdx="MIT",
        topics=["cli", "python", "oss"],
        default_branch="main",
        created_at=created,
        updated_at=recent,
        pushed_at=recent,
        latest_release="v0.3.1",
        latest_release_url="https://github.com/example/example-project/releases/tag/v0.3.1",
        contributors_count=3,
        has_readme=True,
        has_ci=True,
        language="Python",
    )
