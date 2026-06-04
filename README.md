# maintainer-proof

Generate an OSS evidence pack for open-source support, credits, grant, and maintainer programs.

`maintainer-proof` is a small CLI for open-source maintainers who need to explain their project clearly: what it does, why it matters, how active it is, and how support would help. It scans a public GitHub repository and generates human-editable Markdown reports you can use as a starting point for applications to OSS programs, infrastructure credits, sponsorship pages, and maintainer support initiatives.

> The generated reports are deliberately editable and transparent about their data sources. They are a first draft, not an automated, verified claim.

## Why this exists

Many useful open-source projects are maintained by one or two people. The work is real, but the evidence is scattered across README files, issues, releases, commits, and GitHub metadata. When maintainers apply for support, they need to answer: What does it do? Who benefits? Is it actively maintained? What is the maintenance burden? How would support help?

`maintainer-proof` turns repository metadata into a structured evidence pack that maintainers can edit and reuse.

## Quickstart

With [uv](https://docs.astral.sh/uv/):

```bash
uvx --from git+https://github.com/linalove770-commits/maintainer-proof maintainer-proof https://github.com/OWNER/REPO --out maintainer-proof-output
```

If the package is installed from PyPI later, this shorter form will work:

```bash
uvx maintainer-proof https://github.com/OWNER/REPO --out maintainer-proof-output
```

Or from source:

```bash
git clone https://github.com/linalove770-commits/maintainer-proof
cd maintainer-proof
uv sync
uv run maintainer-proof OWNER/REPO --out maintainer-proof-output --json
```

You can pass a full URL or the short `OWNER/REPO` form.

## Generated files

```text
maintainer-proof-output/
  OSS_EVIDENCE.md        # project evidence page
  APPLICATION_DRAFT.md   # editable application draft
  REPO_HEALTH.md         # transparent health score breakdown
  maintainer-proof.json  # machine-readable data (with --json)
```

## Example output

See [`examples/sample-output/`](examples/sample-output) for a full example generated from mock data. A snippet:

```md
# OSS Evidence Pack: example-project

## Repository Signals

| Signal | Value |
| --- | --- |
| License | MIT |
| Stars | 128 |
| Contributors | 3 |
| Latest release | v0.3.1 |

## Repository Health

**Score: 100/100 (grade A)**
```

## Terminal output

The CLI prints a Rich summary table of the key signals and the paths of the generated files. (Add a screenshot here.)

## How the health score works

The score is a transparent heuristic (max 100), not an official rating. Each factor adds a fixed number of points:

| Factor | Points |
| --- | --- |
| License present | 15 |
| README present | 15 |
| Recent activity (<= 90 days) | 20 |
| At least one release | 15 |
| More than one contributor | 10 |
| CI workflows present | 10 |
| Topics set | 5 |
| Description present | 5 |
| Issue tracker in use | 5 |

`REPO_HEALTH.md` lists exactly which factors were awarded and why.

## GitHub token

The CLI works without authentication for public repositories, but GitHub API rate limits are lower. For higher limits set a token:

```bash
export GITHUB_TOKEN=ghp_your_token_here   # or pass --token
```

## Use cases

- Applying to open-source credits / support programs (e.g. Codex for Open Source).
- Preparing GitHub Sponsors profile material.
- Writing project sustainability or impact docs.
- Generating a maintainer handoff summary.

## Roadmap

- [ ] GitLab support.
- [ ] GitHub Action mode (refresh the pack on release).
- [ ] More OSS program templates.
- [ ] `FUNDING.md` generator.
- [ ] Dependency / security evidence section.
- [ ] Better maintainer-burden signals.

## Contributing

Contributions are welcome — see [CONTRIBUTING.md](CONTRIBUTING.md). Good first issues are labeled in the issue tracker.

## Development

```bash
uv sync --extra dev
uv run pytest
uv run ruff check .
uv run ruff format --check .
```

## License

[MIT](LICENSE)
