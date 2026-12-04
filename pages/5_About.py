"""Research context and conference notes."""

import streamlit as st

from src.ui_helpers import cached_results

results = cached_results()
st.title(
    "District-Level Flood Damage Prediction in Pakistan with Hierarchical "
    "Models and Conformal Intervals"
)
st.write(
    "This demonstration accompanies a study of event-level flood damage "
    "estimation, district-level prediction limits, and conformal uncertainty "
    "in Pakistan."
)

st.subheader("GUI sections and paper components")
st.markdown(
    """
- **Home:** motivation and the hierarchical two-branch architecture (Sections 1–4).
- **Data Explorer:** source datasets and exploratory analysis (Section 1).
- **Predictor:** gated branch estimates and uncertainty intervals (Sections 2–4 and 7).
- **Model Performance:** LOEO baselines, coverage, and national statistics (Sections 5–9).
- **About:** scope, limitations, and citation.
"""
)

st.subheader("Limitations and future work")
st.markdown(
    """
- The district-level training set contains only 30 district-event records.
- Four events are available for the reported LOEO model evaluation.
- The present demo uses the published tabular damage-model features; duration estimates
  flood extent when a satellite-derived measurement is unavailable.
- SAR imagery and Urdu-language social-media signals are future work and are not
  included in the reported results.
- Predictions are research estimates, not official forecasts or emergency guidance.
"""
)

st.subheader("Conference talking points")
houses = results["houses"]
deaths = results["deaths"]
learned_models = ("ridge", "rf", "xgboost", "lightgbm", "mlp")
best_learned = min(learned_models, key=lambda name: houses[name]["mae_log"])
houses_2025_coverage = houses["gated"]["coverage_by_event"]["2025"]
st.markdown(
    f"""
1. The district dataset contains **{results['dataset']['n_records']}** records across four flood episodes.
2. For houses damaged, the training-set mean has log-scale MAE **{houses['naive_mean']['mae_log']:.2f}**, lower than the best learned model (**{best_learned}**, **{houses[best_learned]['mae_log']:.2f}**).
3. For deaths, the best flat models show modest within-event ranking skill: **{deaths['rf']['spearman_within']:.3f}** for random forest and **{deaths['lightgbm']['spearman_within']:.3f}** for LightGBM.
4. The gated model's pooled 90% interval coverage is **{houses['gated']['coverage90']:.0%}** for houses and **{deaths['gated']['coverage90']:.0%}** for deaths; house coverage is **{houses_2025_coverage:.0%}** for 2025.
5. Operational estimates should be event-level and accompanied by wide, recalibrated intervals; stronger district exposure data and timely reporting are needed.
"""
)

st.subheader("How to cite")
st.write(
    "Cite the associated paper: “District-Level Flood Damage Prediction in "
    "Pakistan with Hierarchical Models and Conformal Intervals.” Add the final "
    "author list, venue, year, and DOI when the proceedings citation is available."
)
