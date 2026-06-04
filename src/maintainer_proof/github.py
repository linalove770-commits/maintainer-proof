"""GitHub URL parsing and a small REST API client."""

from __future__ import annotations

import os
import re
from urllib.parse import urlparse

import httpx

from .models import RepoEvidence, RepoRef

GITHUB_API = "https://api.github.com"


class GitHubError(RuntimeError):
    """Base error for GitHub API interactions."""


class RepoNotFoundError(GitHubError):
    """Raised when a repository (or sub-resource) returns 404."""


class RateLimitError(GitHubError):
    """Raised when the GitHub API rate limit is exhausted."""


def parse_repo_ref(value: str) -> RepoRef:
    """Parse a GitHub URL or ``OWNER/REPO`` string into a :class:`RepoRef`."""
    raw = (value or "").strip()
    if not raw:
        raise ValueError("Empty repository reference")

    candidate = raw
    if candidate.startswith(("http://", "https://", "ssh://")):
        candidate = urlparse(candidate).path
    elif candidate.startswith("git@"):
        # git@github.com:owner/repo.git
        candidate = candidate.partition(":")[2]
    elif candidate.startswith(("github.com/", "www.github.com/")):
        candidate = candidate.split("/", 1)[1]

    candidate = candidate.strip("/")
    if candidate.endswith(".git"):
        candidate = candidate[: -len(".git")]

    parts = [p for p in candidate.split("/") if p]
    if len(parts) < 2:
        raise ValueError(f"Could not parse owner/repo from: {value!r}")
    return RepoRef(owner=parts[0], name=parts[1])


def _count_from_link_header(resp: httpx.Response) -> int | None:
    """Read the total page count from a ``Link`` header (rel="last")."""
    link = resp.headers.get("Link")
    if not link:
        return None
    match = re.search(r'[?&]page=(\d+)>;\s*rel="last"', link)
    return int(match.group(1)) if match else None


class GitHubClient:
    """Minimal httpx-based client for public GitHub repository metadata."""

    def __init__(
        self,
        token: str | None = None,
        *,
        base_url: str = GITHUB_API,
        timeout: float = 15.0,
        client: httpx.Client | None = None,
    ) -> None:
        self.token = token or os.environ.get("GITHUB_TOKEN") or None
        self.base_url = base_url.rstrip("/")
        headers = {
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "maintainer-proof",
        }
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        self._client = client or httpx.Client(
            headers=headers, timeout=timeout, follow_redirects=True
        )
        self._owns_client = client is None

    def __enter__(self) -> GitHubClient:
        return self

    def __exit__(self, *exc: object) -> None:
        self.close()

    def close(self) -> None:
        if self._owns_client:
            self._client.close()

    def _get(self, path: str, *, params: dict | None = None) -> httpx.Response:
        url = f"{self.base_url}{path}"
        try:
            resp = self._client.get(url, params=params)
        except httpx.HTTPError as exc:
            raise GitHubError(f"Network error contacting GitHub: {exc}") from exc
        if resp.status_code == 404:
            raise RepoNotFoundError(f"Not found: {path}")
        if resp.status_code in (403, 429) and resp.headers.get("X-RateLimit-Remaining") == "0":
            raise RateLimitError(
                "GitHub API rate limit exceeded. Set GITHUB_TOKEN for higher limits."
            )
        if resp.status_code >= 400:
            raise GitHubError(f"GitHub API error {resp.status_code} for {path}: {resp.text[:200]}")
        return resp

    def fetch_evidence(self, ref: RepoRef) -> RepoEvidence:
        """Fetch repository metadata and best-effort enrichments."""
        repo = self._get(f"/repos/{ref.owner}/{ref.name}").json()
        license_obj = repo.get("license") or {}
        evidence = RepoEvidence(
            ref=ref,
            description=repo.get("description"),
            html_url=repo.get("html_url"),
            homepage=repo.get("homepage") or None,
            stars=repo.get("stargazers_count", 0),
            forks=repo.get("forks_count", 0),
            watchers=repo.get("subscribers_count") or repo.get("watchers_count", 0),
            open_issues=repo.get("open_issues_count", 0),
            license_name=license_obj.get("name"),
            license_spdx=license_obj.get("spdx_id"),
            topics=repo.get("topics") or [],
            default_branch=repo.get("default_branch"),
            created_at=repo.get("created_at"),
            updated_at=repo.get("updated_at"),
            pushed_at=repo.get("pushed_at"),
            archived=repo.get("archived", False),
            language=repo.get("language"),
        )
        self._augment_release(ref, evidence)
        self._augment_contributors(ref, evidence)
        self._augment_readme(ref, evidence)
        self._augment_ci(ref, evidence)
        return evidence

    def _augment_release(self, ref: RepoRef, evidence: RepoEvidence) -> None:
        try:
            data = self._get(f"/repos/{ref.owner}/{ref.name}/releases/latest").json()
        except GitHubError:
            return  # no releases, or transient: leave as None
        evidence.latest_release = data.get("tag_name") or data.get("name")
        evidence.latest_release_url = data.get("html_url")

    def _augment_contributors(self, ref: RepoRef, evidence: RepoEvidence) -> None:
        try:
            resp = self._get(
                f"/repos/{ref.owner}/{ref.name}/contributors",
                params={"per_page": 1, "anon": "true"},
            )
        except GitHubError:
            return
        count = _count_from_link_header(resp)
        if count is None:
            count = len(resp.json())
        evidence.contributors_count = count

    def _augment_readme(self, ref: RepoRef, evidence: RepoEvidence) -> None:
        try:
            self._get(f"/repos/{ref.owner}/{ref.name}/readme")
        except GitHubError:
            evidence.has_readme = False
            return
        evidence.has_readme = True

    def _augment_ci(self, ref: RepoRef, evidence: RepoEvidence) -> None:
        try:
            data = self._get(f"/repos/{ref.owner}/{ref.name}/actions/workflows").json()
        except GitHubError:
            return
        evidence.has_ci = (data.get("total_count") or 0) > 0
