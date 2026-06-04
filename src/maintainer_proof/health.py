"""Transparent, heuristic repository health scoring."""

from __future__ import annotations

from .models import HealthFactor, HealthScore, RepoEvidence

RECENT_PUSH_DAYS = 90


def calculate_health_score(evidence: RepoEvidence) -> HealthScore:
    """Compute a transparent health score (max 100) from repository signals.

    The score is a heuristic to highlight gaps (missing license, no CI, stale
    activity), not an authoritative measure of project quality.
    """
    days = evidence.days_since_push
    recent = days is not None and days <= RECENT_PUSH_DAYS
    contributors = evidence.contributors_count

    factors = [
        HealthFactor(
            key="license",
            label="License present",
            points=15,
            awarded=bool(evidence.license_name or evidence.license_spdx),
            detail=evidence.license_name or evidence.license_spdx or "No license detected",
        ),
        HealthFactor(
            key="readme",
            label="README present",
            points=15,
            awarded=evidence.has_readme,
            detail="README found" if evidence.has_readme else "No README detected",
        ),
        HealthFactor(
            key="recent_push",
            label=f"Recent activity (<= {RECENT_PUSH_DAYS} days)",
            points=20,
            awarded=recent,
            detail=(f"Last push {days} days ago" if days is not None else "Unknown last push"),
        ),
        HealthFactor(
            key="release",
            label="At least one release",
            points=15,
            awarded=bool(evidence.latest_release),
            detail=evidence.latest_release or "No releases found",
        ),
        HealthFactor(
            key="contributors",
            label="More than one contributor",
            points=10,
            awarded=(contributors or 0) > 1,
            detail=(
                f"{contributors} contributors"
                if contributors is not None
                else "Unknown contributors"
            ),
        ),
        HealthFactor(
            key="topics",
            label="Topics set",
            points=5,
            awarded=len(evidence.topics) > 0,
            detail=", ".join(evidence.topics) if evidence.topics else "No topics",
        ),
        HealthFactor(
            key="description",
            label="Description present",
            points=5,
            awarded=bool(evidence.description),
            detail=evidence.description or "No description",
        ),
        HealthFactor(
            key="ci",
            label="CI workflows present",
            points=10,
            awarded=evidence.has_ci,
            detail="Workflows found" if evidence.has_ci else "No CI workflows detected",
        ),
        HealthFactor(
            key="issues",
            label="Issue tracker in use",
            points=5,
            awarded=evidence.open_issues > 0,
            detail=f"{evidence.open_issues} open issues",
        ),
    ]
    return HealthScore(factors=factors)
