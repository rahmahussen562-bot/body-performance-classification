# Body Performance Classification — Machine Learning Project

[![CI](https://github.com/rahmahussen562-bot/body-performance-classification/actions/workflows/ci.yml/badge.svg)](https://github.com/rahmahussen562-bot/body-performance-classification/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![scikit-learn](https://img.shields.io/badge/scikit--learn-ML-orange.svg)](https://scikit-learn.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-App-red.svg)](https://streamlit.io/)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

An end-to-end machine learning pipeline that predicts a person's **body
performance grade (A / B / C / D)** from physical fitness measurements such as
age, body composition, grip force, flexibility, and exercise repetitions.

The project covers the full workflow: exploratory data analysis, data cleaning,
feature engineering, model training, evaluation, fairness checks, the export of
deployment-ready artifacts, and a runnable web app.

## Table of contents

- [Problem statement](#problem-statement)
- [Features](#features)
- [Results at a glance](#results-at-a-glance)
- [Project structure](#project-structure)
- [The pipeline](#the-pipeline)
- [Getting started](#getting-started)
- [Run the web app](#run-the-web-app)
- [Run with Docker](#run-with-docker)
- [Using the saved model](#using-the-saved-model)
- [Configuration](#configuration)
- [Testing & linting](#testing--linting)
- [Dataset](#dataset)
- [Tech stack](#tech-stack)
- [Contributing](#contributing)
- [Future improvements](#future-improvements)
- [Author](#author)
- [License](#license)

## Problem statement

Given a set of physical-fitness measurements — age, body composition, blood
pressure, grip force, flexibility, and exercise repetitions — predict a person's
overall **body performance grade (A–D)**. The goal is an accurate, fair, and
reproducible classifier that handles class imbalance, avoids leakage between the
train and test splits, and exports cleanly to a deployment-ready artifact for
real-time single-record predictions.

## Features

- **Complete ML workflow** — EDA, cleaning, feature engineering, training, and
  evaluation captured in ordered, reproducible notebooks.
- **Engineered interaction features** — `weight_x_bodyfat`, `age_x_bodyfat`, and
  `grip_x_broadjump` to capture non-linear relationships.
- **Class-imbalance handling** — SMOTE applied during training.
- **Fairness check** — gender-parity gap measured before the model is shipped.
- **Reusable inference module** — `src/predict.py` reproduces the exact feature
  engineering for single-record predictions.
- **Interactive web app** — a Streamlit UI for instant predictions.
- **Production tooling** — Docker image, CI (lint + test + build), and a full
  test suite.

## Results at a glance

| Metric | Value |
| --- | --- |
| Test accuracy | ~87.6% |
| Cross-validation | ~85.0% (±2%) |
| Gender fairness gap | ~0.4% (passes parity check) |
| Records after cleaning | 13,390 (4 impossible records removed) |
| Strongest predictor | Grip force (r ≈ 0.78) |

*Figures are taken from the project notebooks and may vary slightly between runs.*

## Project structure

```
body-performance-classification/
├── README.md
├── LICENSE
├── CONTRIBUTING.md
├── CODE_OF_CONDUCT.md
├── SECURITY.md
├── CHANGELOG.md
├── requirements.txt
├── requirements-dev.txt
├── pyproject.toml                  # Ruff + Black + pytest config
├── .env.example                    # Optional configuration template
├── .gitignore
├── .dockerignore
├── Dockerfile                      # Containerized Streamlit app
├── app.py                          # Streamlit web app
├── src/
│   ├── __init__.py
│   └── predict.py                  # Reusable inference module
├── tests/
│   └── test_predict.py             # Unit tests (run without model artifacts)
├── data/
│   ├── bodyPerformance.csv         # Raw dataset
│   └── processed/                  # Train/test splits produced by the pipeline
├── models/
│   ├── scaler.pkl                  # Fitted StandardScaler
│   ├── encoders.pkl                # Fitted label encoder(s)
│   └── best_model.pkl              # Trained classifier (export from notebook 03)
├── notebooks/
│   ├── 01_eda_data_cleaning.ipynb
│   ├── 02_feature_engineering.ipynb
│   ├── 03_model_testing_deployment.ipynb
│   ├── 04_ml_pipeline.ipynb
│   ├── 05_final_consolidated.ipynb
│   └── archive/                    # Earlier/experimental notebook versions
├── docs/                           # Project handbook and supporting docs
└── .github/
    ├── workflows/ci.yml            # Lint, test, and Docker build
    ├── ISSUE_TEMPLATE/
    └── PULL_REQUEST_TEMPLATE.md
```

## The pipeline

1. **EDA & data cleaning** (`01_eda_data_cleaning.ipynb`) — distribution and
   correlation analysis, IQR-based outlier detection, and domain filtering to
   remove physically impossible records.
2. **Feature engineering** (`02_feature_engineering.ipynb`) — stratified 80/20
   split, label encoding, `StandardScaler`, interaction features
   (`weight_x_bodyfat`, `age_x_bodyfat`, `grip_x_broadjump`), and **SMOTE** to
   address class imbalance.
3. **Model testing & deployment** (`03_model_testing_deployment.ipynb`) —
   comparison of multiple classifiers, confusion matrices, cross-validation, and
   a gender-fairness check before exporting the best model.
4. **Pipeline & consolidation** (`04_ml_pipeline.ipynb`,
   `05_final_consolidated.ipynb`) — the steps assembled into a reproducible flow.

## Getting started

```bash
# 1. Clone the repository
git clone https://github.com/rahmahussen562-bot/body-performance-classification.git
cd body-performance-classification

# 2. Create and activate a virtual environment
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Launch Jupyter and run the notebooks in order (01 -> 04)
jupyter notebook
```

## Run the web app

The Streamlit app takes the raw fitness measurements and returns a predicted
performance grade. It needs `models/best_model.pkl` (export it from notebook 03)
alongside `scaler.pkl` and `encoders.pkl`.

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Run with Docker

```bash
docker build -t body-performance-classification .
docker run -p 8501:8501 body-performance-classification
# open http://localhost:8501
```

## Using the saved model

```python
from src.predict import predict_one

result = predict_one({
    "age": 27, "gender": "M", "height_cm": 172.3, "weight_kg": 75.24,
    "body fat_%": 21.3, "diastolic": 80.0, "systolic": 130.0,
    "gripForce": 54.9, "sit and bend forward_cm": 18.4,
    "sit-ups counts": 60.0, "broad jump_cm": 217.0,
})
print(result)  # {'prediction': 'C', 'probabilities': {...}}
```

## Configuration

The project runs with zero configuration by default. Optional settings can be
provided via environment variables (copy `.env.example` to `.env`):

| Variable | Default | Purpose |
| --- | --- | --- |
| `BODY_PERF_MODELS_DIR` | `models/` | Directory holding the `.pkl` artifacts. |
| `STREAMLIT_SERVER_PORT` | `8501` | Port the Streamlit app binds to. |

## Testing & linting

```bash
pip install -r requirements-dev.txt

pytest             # run the unit tests
ruff check .       # lint and import-order checks
black --check .    # formatting check
```

The unit tests under `tests/` validate the feature-engineering layer and run
without the trained model, so they pass in CI even when the `.pkl` files are
absent. The same checks run automatically on every push and pull request.

## Dataset

Based on the public **Body Performance** dataset (physical fitness measurements
labeled with a performance grade A–D). The raw file is included at
`data/bodyPerformance.csv`. No 