"""Tests for health scoring."""

from __future__ import annotations

from datetime import UTC

from maintainer_proof.health import calculate_health_score
from maintainer_proof.models import RepoEvidence, RepoRef


def test_full_health_scores_100(sample_evidence: RepoEvidence) -> None:
    score = calculate_health_score(sample_evidence)
    assert score.max_total == 100
    assert score.total == 100
    assert score.grade == "A"
    assert all(f.awarded for f in score.factors)


def test_empty_repo_scores_zero() -> None:
    score = calculate_health_score(RepoEvidence(ref=RepoRef("a", "b")))
    assert score.total == 0
    assert score.percent == 0
    assert score.grade == "E"
    assert all(not f.awarded for f in score.factors)


def test_missing_license_loses_15(sample_evidence: RepoEvidence) -> None:
    sample_evidence.license_name = None
    sample_evidence.license_spdx = None
    score = calculate_health_score(sample_evidence)
    assert score.total == 85
    assert any(f.key == "license" and not f.awarded for f in score.factors)


def test_stale_push_not_recent() -> None:
    from datetime import datetime, timedelta

    old = (datetime.now(UTC) - timedelta(days=400)).isoformat()
    score = calculate_health_score(RepoEvidence(ref=RepoRef("a", "b"), pushed_at=old))
    recent = next(f for f in score.factors if f.key == "recent_push")
    assert not recent.awarded
