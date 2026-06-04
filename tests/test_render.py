"""Tests for Markdown rendering."""

from __future__ import annotations

from pathlib import Path

from maintainer_proof.health import calculate_health_score
from maintainer_proof.models import RepoEvidence, build_payload
from maintainer_proof.render import REPORTS, render_all, render_report


def test_evidence_report_contains_key_fields(sample_evidence: RepoEvidence) -> None:
    health = calculate_health_score(sample_evidence)
    text = render_report("OSS_EVIDENCE.md", sample_evidence, health)
    assert "example/example-project" in text
    assert "MIT" in text
    assert "128" in text  # stars
    assert "Repository Health" in text


def test_health_report_lists_factors(sample_evidence: RepoEvidence) -> None:
    health = calculate_health_score(sample_evidence)
    text = render_report("REPO_HEALTH.md", sample_evidence, health)
    assert "License present" in text
    assert "grade A" in text


def test_render_all_writes_every_file(tmp_path: Path, sample_evidence: RepoEvidence) -> None:
    written = render_all(sample_evidence, tmp_path)
    assert set(written) == set(REPORTS)
    for name in REPORTS:
        path = tmp_path / name
        assert path.exists()
        assert path.read_text(encoding="utf-8").strip()


def test_build_payload_shape(sample_evidence: RepoEvidence) -> None:
    health = calculate_health_score(sample_evidence)
    payload = build_payload(sample_evidence, health, "0.1.0")
    assert payload["version"] == "0.1.0"
    assert payload["repo"]["slug"] == "example/example-project"
    assert payload["health"]["total"] == 100
    assert len(payload["health"]["factors"]) == len(health.factors)
