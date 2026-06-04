"""Tests for GitHub repository reference parsing."""

from __future__ import annotations

import pytest

from maintainer_proof import parse_repo_ref
from maintainer_proof.models import RepoRef


@pytest.mark.parametrize(
    "value",
    [
        "https://github.com/psf/requests",
        "http://github.com/psf/requests",
        "https://github.com/psf/requests/",
        "https://github.com/psf/requests.git",
        "https://github.com/psf/requests/tree/main",
        "github.com/psf/requests",
        "www.github.com/psf/requests",
        "git@github.com:psf/requests.git",
        "psf/requests",
        "  psf/requests  ",
    ],
)
def test_parse_repo_ref_valid(value: str) -> None:
    assert parse_repo_ref(value) == RepoRef("psf", "requests")


@pytest.mark.parametrize(
    "value",
    ["", "   ", "notaurl", "https://github.com/onlyowner", "/", "github.com/"],
)
def test_parse_repo_ref_invalid(value: str) -> None:
    with pytest.raises(ValueError):
        parse_repo_ref(value)
