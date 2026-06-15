# Changelog

All notable changes to this project are documented here. The format is based on
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and this project
adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- Community health files: `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `SECURITY.md`,
  `CHANGELOG.md`.
- GitHub issue templates, pull request template, and a CI workflow (lint, test,
  Docker build).
- Unit tests for the feature-engineering layer (`tests/test_predict.py`).
- `pyproject.toml` (Ruff + Black + pytest config), `requirements-dev.txt`, and
  `.env.example`.
- Environment-configurable model directory via `BODY_PERF_MODELS_DIR`.
- Input validation and structured logging in `src/predict.py`.
- Streamlit artifact caching (`@st.cache_resource`) for faster predictions.

### Changed
- Dockerfile now runs as a non-root user and uses a stdlib-based health check
  (the previous `curl` check could never succeed on `python:3.11-slim`).

### Fixed
- Replaced a bare `except Exception` that silently swallowed scaler errors with
  a narrowed, logged fallback.

## [1.0.0] - 2026-06-13

### Added
- Initial public release: EDA, feature engineering, model training, fairness
  checks, Streamlit app, Dockerfile, and reusable inference module.
