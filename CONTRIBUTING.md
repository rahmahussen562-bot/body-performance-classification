# Contributing

Thanks for your interest in improving **Body Performance Classification**! This
guide explains how to set up the project and submit changes.

## Getting started

1. Fork the repository and clone your fork.
2. Create and activate a virtual environment:
   ```bash
   python -m venv .venv
   source .venv/bin/activate        # Windows: .venv\Scripts\activate
   ```
3. Install the development dependencies:
   ```bash
   pip install -r requirements-dev.txt
   ```

## Development workflow

- Create a feature branch from `main`: `git checkout -b feat/short-description`.
- Keep changes focused; one logical change per pull request.
- Follow [Conventional Commits](https://www.conventionalcommits.org/) for commit
  messages (`feat:`, `fix:`, `docs:`, `chore:`, `test:`, `refactor:`).

## Code style

This project uses [Ruff](https://docs.astral.sh/ruff/) for linting and import
sorting, and [Black](https://black.readthedocs.io/) for formatting. Run both
before committing:

```bash
ruff check .
black .
```

## Tests

Add or update tests for any code change and make sure the suite passes:

```bash
pytest
```

The unit tests under `tests/` deliberately avoid loading the trained model, so
they run anywhere without the `.pkl` artifacts.

## Pull requests

- Ensure `ruff check .`, `black --check .`, and `pytest` all pass — CI runs the
  same checks on every PR.
- Fill in the pull request template and link any related issues.
- Update `CHANGELOG.md` under the `[Unreleased]` heading.

By contributing, you agree that your contributions are licensed under the
project's [MIT License](LICENSE).
