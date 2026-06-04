"""Tests for the CLI (GitHub access is mocked)."""

from __future__ import annotations

from dataclasses import replace
from pathlib import Path

from typer.testing import CliRunner

from maintainer_proof import cli as cli_module
from maintainer_proof.cli import app
from maintainer_proof.models import RepoEvidence, RepoRef

runner = CliRunner()


def _fake_client(evidence: RepoEvidence):
    class FakeClient:
        def __init__(self, *args: object, **kwargs: object) -> None:
            pass

        def __enter__(self) -> FakeClient:
            return self

        def __exit__(self, *exc: object) -> bool:
            return False

        def fetch_evidence(self, ref: RepoRef) -> RepoEvidence:
            return replace(evidence, ref=ref)

    return FakeClient


def test_cli_generates_files(tmp_path: Path, monkeypatch, sample_evidence: RepoEvidence) -> None:
    monkeypatch.setattr(cli_module, "GitHubClient", _fake_client(sample_evidence))
    out = tmp_path / "out"
    result = runner.invoke(app, ["example/example-project", "--out", str(out), "--json"])
    assert result.exit_code == 0, result.output
    assert (out / "OSS_EVIDENCE.md").exists()
    assert (out / "APPLICATION_DRAFT.md").exists()
    assert (out / "REPO_HEALTH.md").exists()
    assert (out / "maintainer-proof.json").exists()


def test_cli_rejects_invalid_repo(tmp_path: Path) -> None:
    result = runner.invoke(app, ["not-a-repo", "--out", str(tmp_path)])
    assert result.exit_code == 2


def test_cli_version() -> None:
    result = runner.invoke(app, ["--version"])
    assert result.exit_code == 0
    assert "maintainer-proof" in result.output
