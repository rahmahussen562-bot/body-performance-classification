# Security Policy

## Supported versions

| Version | Supported |
| ------- | --------- |
| 1.x     | ✅        |

## Reporting a vulnerability

If you discover a security vulnerability, please **do not open a public issue**.
Instead, report it privately through GitHub's
[security advisories](https://github.com/rahmahussen562-bot/body-performance-classification/security/advisories/new)
so it can be addressed before disclosure.

Please include:

- A description of the issue and its potential impact.
- Steps to reproduce.
- Any suggested remediation, if known.

You can expect an initial response within a few days.

## Scope and data handling

- This project ships **no secrets, credentials, or API keys**. Configuration is
  handled through environment variables (see `.env.example`); real `.env` files
  are git-ignored and must never be committed.
- The bundled dataset (`data/bodyPerformance.csv`) contains physical fitness
  measurements only and **no personal or identifying information**.
- Model artifacts (`.pkl`) are loaded with `pickle`. Only load `.pkl` files you
  trust, as unpickling untrusted data can execute arbitrary code.
