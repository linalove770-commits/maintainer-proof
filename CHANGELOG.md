# Changelog

All notable changes to this project are documented here. The format is based on
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project
adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2026-06-05

### Added

- Initial public release.
- Parse GitHub repository references from URLs or `OWNER/REPO`.
- Fetch public repository metadata via the GitHub REST API (no auth required;
  uses `GITHUB_TOKEN` when present for higher rate limits).
- Best-effort enrichment: latest release, contributor count, README presence,
  CI workflow presence.
- Transparent repository health score (max 100) with per-factor breakdown.
- Generate `OSS_EVIDENCE.md`, `APPLICATION_DRAFT.md`, and `REPO_HEALTH.md`
  from Jinja2 templates, plus `maintainer-proof.json` with `--json`.
- Rich terminal summary.
- Test suite (parsing, health scoring, rendering, CLI) and GitHub Actions CI.

[0.1.0]: https://github.com/linalove770-commits/maintainer-proof/releases/tag/v0.1.0
