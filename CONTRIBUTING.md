# Contributing to maintainer-proof

Thanks for your interest in improving `maintainer-proof`. Contributions of all
sizes are welcome — bug reports, docs, tests, and features.

## Development setup

This project uses [uv](https://docs.astral.sh/uv/).

```bash
git clone https://github.com/linalove770-commits/maintainer-proof
cd maintainer-proof
uv sync --extra dev
```

## Checks

Please run these before opening a pull request:

```bash
uv run pytest
uv run ruff check .
uv run ruff format .
```

## Guidelines

- Keep the implementation small and well-tested; prefer clarity over cleverness.
- Generated Markdown must stay human-editable and must not make unverifiable claims.
- Add or update tests for any behavior change.
- Update `CHANGELOG.md` under an "Unreleased" or the next version heading.

## Good first issues

Look for issues labeled `good first issue` and `help wanted` in the tracker.

## Reporting bugs

Open an issue with the command you ran, the repository you targeted (if public),
and the full output. Please do not include tokens or other secrets.
