"""Streamlit app for the Body Performance Classification model.

Run locally:
    pip install -r requirements.txt
    streamlit run app.py

Requires ``models/best_model.pkl`` (export it from notebook 03), plus
``models/scaler.pkl`` and ``models/encoders.pkl``.
"""

import logging

import streamlit as st

from src.predict import load_artifacts, predict_one

logging.basicConfig(level=logging.INFO)

st.set_page_config(page_title="Body Performance Classifier", page_icon="💪")


@st.cache_resource(show_spinner="Loading model…")
def get_artifacts():
    """Load and cache the model artifacts once per session."""
    return load_artifacts()


st.title("Body Performance Classifier")
st.caption(
    "Predicts a fitness performance grade (A = best, D = lowest) from physical measurements."
)

with st.form("inputs"):
    col1, col2 = st.columns(2)
    with col1:
        age = st.number_input("Age", 10, 100, 27)
        gender = st.selectbox("Gender", ["M", "F"])
        height_cm = st.number_input("Height (cm)", 120.0, 220.0, 172.3)
        weight_kg = st.number_input("Weight (kg)", 30.0, 200.0, 75.24)
        body_fat = st.number_input("Body fat (%)", 1.0, 60.0, 21.3)
        diastolic = st.number_input("Diastolic", 40.0, 140.0, 80.0)
    with col2:
        systolic = st.number_input("Systolic", 70.0, 220.0, 130.0)
        grip = st.number_input("Grip force", 0.0, 100.0, 54.9)
        sit_bend = st.number_input("Sit & bend forward (cm)", -30.0, 60.0, 18.4)
        situps = st.number_input("Sit-ups count", 0.0, 100.0, 60.0)
        broad_jump = st.number_input("Broad jump (cm)", 50.0, 350.0, 217.0)
    submitted = st.form_submit_button("Predict")

if submitted:
    raw = {
        "age": age,
        "gender": gender,
        "height_cm": height_cm,
        "weight_kg": weight_kg,
        "body fat_%": body_fat,
        "diastolic": diastolic,
        "systolic": systolic,
        "gripForce": grip,
        "sit and bend forward_cm": sit_bend,
        "sit-ups counts": situps,
        "broad jump_cm": broad_jump,
    }
    try:
        result = predict_one(raw, artifacts=get_artifacts())
        st.success(f"Predicted performance grade: **{result['prediction']}**")
        if "probabilities" in result:
            st.bar_chart(result["probabilities"])
    except FileNotFoundError as exc:
        st.error(
            "Model artifacts are missing. Export `best_model.pkl` from "
            f"notebook 03 into the `models/` folder.\n\n{exc}"
        )
    except Exception as exc:  # noqa: BLE001 - surface any runtime error to the UI
        logging.exception("Prediction failed")
        st.error(f"Prediction failed: {exc}")
