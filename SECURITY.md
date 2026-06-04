# Security Policy

## Supported versions

`maintainer-proof` is in early development. Security fixes target the latest
released version on the `main` branch.

## Reporting a vulnerability

Please report suspected vulnerabilities privately using GitHub's
[private security advisories](https://github.com/linalove770-commits/maintainer-proof/security/advisories/new)
rather than a public issue. We aim to acknowledge reports within a few days.

## Handling of tokens and data

- `maintainer-proof` only reads **public** GitHub data via the REST API.
- A `GITHUB_TOKEN` is optional and used only to raise rate limits. It is read
  from the `--token` flag or the `GITHUB_TOKEN` environment variable and is
  never written to generated reports or logged.
- Generated reports contain only public repository metadata. Review them before
  sharing.
