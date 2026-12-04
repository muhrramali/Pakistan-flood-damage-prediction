"""Streamlit entry point and five-page navigation."""

from pathlib import Path

import streamlit as st

from src.train_model import RESULTS_PATH


st.set_page_config(
    page_title=(
        "District-Level Flood Damage Prediction in Pakistan with Hierarchical "
        "Models and Conformal Intervals"
    ),
    page_icon="🌊",
    layout="wide",
)

if not RESULTS_PATH.exists():
    st.error(
        "Published results are missing. Run run_all.bat (Windows) or "
        "run_all.sh (Linux/macOS) from the project folder first."
    )
    st.stop()

pages_dir = Path(__file__).resolve().parent / "pages"
navigation = st.navigation(
    [
        st.Page(pages_dir / "1_Home.py", title="Home", icon="🏠", default=True),
        st.Page(pages_dir / "2_Data_Explorer.py", title="Data Explorer", icon="📊"),
        st.Page(pages_dir / "3_Predictor.py", title="Predictor", icon="🎯"),
        st.Page(
            pages_dir / "4_Model_Performance.py",
            title="Model Performance",
            icon="📈",
        ),
        st.Page(pages_dir / "5_About.py", title="About", icon="ℹ️"),
    ]
)
navigation.run()
