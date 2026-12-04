"""Cached data and model accessors used by the Streamlit pages."""

import json
from pathlib import Path
from typing import Any

import joblib
import streamlit as st

from src.data_loader import load_district, load_events, load_national, load_province
from src.train_model import MODEL_PATH, RESULTS_PATH, train_all


@st.cache_data(show_spinner=False)
def cached_district():
    return load_district()


@st.cache_data(show_spinner=False)
def cached_national():
    return load_national()


@st.cache_data(show_spinner=False)
def cached_events():
    return load_events()


@st.cache_data(show_spinner=False)
def cached_province():
    return load_province()


@st.cache_data(show_spinner=False)
def cached_results() -> dict[str, Any]:
    with RESULTS_PATH.open(encoding="utf-8") as results_file:
        return json.load(results_file)


@st.cache_resource(show_spinner="Loading the trained demo models...")
def cached_model_artifacts() -> dict[str, Any]:
    if not MODEL_PATH.exists():
        train_all()
    return joblib.load(MODEL_PATH)


def project_root() -> Path:
    return Path(__file__).resolve().parents[1]
