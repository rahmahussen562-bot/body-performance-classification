"""Reusable inference for the Body Performance Classification model.

Reproduces the feature engineering from ``notebooks/02_feature_engineering.ipynb``
(gender encoding, interaction features) and applies the fitted scaler before
predicting the performance grade (A / B / C / D).

Expected artifacts in ``models/`` (override the directory with the
``BODY_PERF_MODELS_DIR`` environment variable):

    - ``scaler.pkl``      -- StandardScaler, fitted
    - ``encoders.pkl``    -- label encoder(s) for the gender column
    - ``best_model.pkl``  -- the trained classifier (export from notebook 03)

Example:
    >>> from src.predict import predict_one
    >>> predict_one({
    ...     "age": 27, "gender": "M", "height_cm": 172.3, "weight_kg": 75.24,
    ...     "body fat_%": 21.3, "diastolic": 80.0, "systolic": 130.0,
    ...     "gripForce": 54.9, "sit and bend forward_cm": 18.4,
    ...     "sit-ups counts": 60.0, "broad jump_cm": 217.0,
    ... })
    {'prediction': 'C', 'probabilities': {...}}
"""

from __future__ import annotations

import logging
import os
import pickle
from pathlib import Path
from typing import Any

import pandas as pd

logger = logging.getLogger(__name__)

# Resolve the artifacts directory. Defaults to the project's ``models/`` folder
# but can be overridden (e.g. in containers or tests) via an environment variable.
MODELS_DIR = Path(
    os.environ.get(
        "BODY_PERF_MODELS_DIR",
        Path(__file__).resolve().parent.parent / "models",
    )
)

# Raw input columns expected from the caller (order matters for display only).
RAW_COLUMNS = [
    "age",
    "gender",
    "height_cm",
    "weight_kg",
    "body fat_%",
    "diastolic",
    "systolic",
    "gripForce",
    "sit and bend forward_cm",
    "sit-ups counts",
    "broad jump_cm",
]

# Final feature order the model was trained on (see ``data/processed/X_train_final.csv``).
FEATURE_ORDER = [
    "age",
    "gender",
    "height_cm",
    "weight_kg",
    "body fat_%",
    "diastolic",
    "systolic",
    "gripForce",
    "sit and bend forward_cm",
    "sit-ups counts",
    "broad jump_cm",
    "weight_x_bodyfat",
    "age_x_bodyfat",
    "grip_x_broadjump",
]


def _load(name: str) -> Any:
    """Load a single pickled artifact from :data:`MODELS_DIR`."""
    path = MODELS_DIR / name
    if not path.exists():
        raise FileNotFoundError(
            f"Missing artifact: {path}. "
            "Export it from the notebooks (best_model.pkl comes from notebook 03)."
        )
    logger.debug("Loading artifact %s", path)
    with open(path, "rb") as fh:
        return pickle.load(fh)


def load_artifacts() -> tuple[Any, Any, Any]:
    """Return ``(scaler, encoders, model)`` loaded from :data:`MODELS_DIR`."""
    return _load("scaler.pkl"), _load("encoders.pkl"), _load("best_model.pkl")


def _encode_gender(value: Any, encoders: Any) -> int:
    """Encode the gender value.

    Accepts either a single fitted ``LabelEncoder`` or a ``{column: encoder}``
    mapping. Falls back to a deterministic M=1 / F=0 mapping when no encoder
    is available.
    """
    enc = encoders.get("gender") if isinstance(encoders, dict) else encoders
    if enc is None:
        logger.warning("No gender encoder found; using fallback M=1/F=0 mapping.")
        return 1 if str(value).upper().startswith("M") else 0
    return int(enc.transform([str(value)])[0])


def build_features(raw: dict, encoders: Any) -> pd.DataFrame:
    """Turn a raw input record into the model-ready feature frame.

    Adds the three interaction features the model was trained on and orders the
    columns to match :data:`FEATURE_ORDER`.
    """
    missing = [c for c in RAW_COLUMNS if c not in raw]
    if missing:
        raise ValueError(f"Missing required input fields: {missing}")

    row = dict(raw)
    row["gender"] = _encode_gender(row.get("gender"), encoders)
    row["weight_x_bodyfat"] = row["weight_kg"] * row["body fat_%"]
    row["age_x_bodyfat"] = row["age"] * row["body fat_%"]
    row["grip_x_broadjump"] = row["gripForce"] * row["broad jump_cm"]
    return pd.DataFrame([[row[c] for c in FEATURE_ORDER]], columns=FEATURE_ORDER)


def predict_one(raw: dict, artifacts: tuple[Any, Any, Any] | None = None) -> dict:
    """Predict the performance grade for a single record.

    Returns ``{'prediction': 'A'..'D', 'probabilities': {...}}``. The
    probabilities key is omitted if the underlying model has no
    ``predict_proba``.

    Pass ``artifacts`` (the tuple returned by :func:`load_artifacts`) to reuse
    already-loaded objects and avoid re-reading the pickles on every call.
    """
    scaler, encoders, model = artifacts if artifacts is not None else load_artifacts()
    features = build_features(raw, encoders)

    try:
        model_input = scaler.transform(features)
    except (ValueError, AttributeError) as exc:
        # The scaler may have been fitted on a different column set than the
        # final feature frame. Log it and fall back to the raw values rather
        # than failing the request silently.
        logger.warning("Scaler.transform failed (%s); using unscaled features.", exc)
        model_input = features.values

    prediction = model.predict(model_input)[0]
    result: dict = {"prediction": str(prediction)}

    if hasattr(model, "predict_proba"):
        classes = [str(c) for c in model.classes_]
        proba = model.predict_proba(model_input)[0]
        result["probabilities"] = {
            cls: round(float(p), 4) for cls, p in zip(classes, proba, strict=False)
        }
    return result


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    sample = {
        "age": 27,
        "gender": "M",
        "height_cm": 172.3,
        "weight_kg": 75.24,
        "body fat_%": 21.3,
        "diastolic": 80.0,
        "systolic": 130.0,
        "gripForce": 54.9,
        "sit and bend forward_cm": 18.4,
        "sit-ups counts": 60.0,
        "broad jump_cm": 217.0,
    }
    print(predict_one(sample))
