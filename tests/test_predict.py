"""Unit tests for the feature-engineering layer of ``src.predict``.

These tests exercise the deterministic logic (encoding, interaction features,
validation) without requiring the trained ``best_model.pkl`` artifact, so they
run in CI without any model files present.
"""

import pytest

from src.predict import FEATURE_ORDER, RAW_COLUMNS, _encode_gender, build_features

SAMPLE = {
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


def test_build_features_column_order():
    df = build_features(SAMPLE, encoders=None)
    assert list(df.columns) == FEATURE_ORDER
    assert len(df) == 1


def test_interaction_features_are_computed():
    df = build_features(SAMPLE, encoders=None).iloc[0]
    assert df["weight_x_bodyfat"] == pytest.approx(75.24 * 21.3)
    assert df["age_x_bodyfat"] == pytest.approx(27 * 21.3)
    assert df["grip_x_broadjump"] == pytest.approx(54.9 * 217.0)


def test_missing_field_raises():
    incomplete = {k: v for k, v in SAMPLE.items() if k != "gripForce"}
    with pytest.raises(ValueError, match="gripForce"):
        build_features(incomplete, encoders=None)


@pytest.mark.parametrize(
    ("value", "expected"),
    [("M", 1), ("Male", 1), ("F", 0), ("Female", 0)],
)
def test_encode_gender_fallback(value, expected):
    assert _encode_gender(value, encoders=None) == expected


def test_feature_order_is_superset_of_raw_columns():
    assert set(RAW_COLUMNS).issubset(set(FEATURE_ORDER))
