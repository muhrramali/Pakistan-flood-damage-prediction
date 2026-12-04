"""Interactive prediction demo."""

import plotly.graph_objects as go
import streamlit as st

from src.predict import predict_damage
from src.ui_helpers import cached_model_artifacts, cached_results


st.title("Predictor")
st.write(
    "Enter event conditions to estimate aggregate houses damaged across the "
    "affected districts."
)
results = cached_results()
learned_models = ("ridge", "rf", "xgboost", "lightgbm", "mlp")
best_learned = min(
    learned_models, key=lambda name: results["houses"][name]["mae_log"]
)
st.warning(
    "Research limitation: in published LOEO results, the training-set mean "
    f"(log-scale MAE {results['houses']['naive_mean']['mae_log']:.2f}) "
    f"outperformed the best learned model ({best_learned}, "
    f"{results['houses'][best_learned]['mae_log']:.2f}) for houses damaged. "
    "Treat this predictor as an exploratory demonstration, not an operational forecast."
)

with st.sidebar.form("prediction_inputs"):
    rainfall = st.slider("Rainfall anomaly (%)", 0, 300, 250)
    duration = st.slider("Flood duration (days)", 0, 90, 70)
    districts = st.slider("Districts hit", 1, 30, 8)
    flood_type = st.selectbox("Flood type", ["riverine", "flash", "urban", "mixed"])
    submitted = st.form_submit_button("Predict damage", type="primary")

if submitted:
    try:
        artifacts = cached_model_artifacts()
        prediction = predict_damage(
            rainfall, duration, districts, flood_type, artifacts=artifacts
        )
    except (FileNotFoundError, ValueError, RuntimeError) as error:
        st.error(f"Prediction could not be completed: {error}")
    else:
        st.metric("Estimated houses damaged", f"{prediction['final_prediction']:,}")
        details = st.columns(3)
        details[0].metric(
            "Hazard branch",
            f"{prediction['hazard_branch']:,}",
            help="Hazard-feature branch estimate.",
        )
        details[1].metric(
            "District branch",
            f"{prediction['district_branch']:,}",
            help="Administrative and district-relative branch estimate.",
        )
        details[2].metric(
            "Gate weight toward district branch",
            f"{prediction['gate_weight']:.3f}",
        )

        lower, upper = prediction["interval_90"]
        chart = go.Figure()
        chart.add_trace(
            go.Scatter(
                x=[prediction["final_prediction"]],
                y=["Houses damaged"],
                mode="markers",
                marker={"size": 12, "color": "#176b87"},
                error_x={
                    "type": "data",
                    "symmetric": False,
                    "array": [upper - prediction["final_prediction"]],
                    "arrayminus": [prediction["final_prediction"] - lower],
                    "color": "#176b87",
                    "thickness": 2,
                    "width": 8,
                },
                hovertemplate=(
                    "Estimate: %{x:,}<br>90% interval: "
                    f"{lower:,}–{upper:,}<extra></extra>"
                ),
            )
        )
        chart.update_layout(
            xaxis_title="Estimated houses damaged",
            yaxis={"visible": False},
            height=230,
            margin={"l": 10, "r": 10, "t": 15, "b": 45},
        )
        st.plotly_chart(chart, width="stretch")
        st.caption(
            f"90% conformal interval: {lower:,}–{upper:,} houses. "
            "Duration is used to estimate flood extent for the hazard branch; "
            "it is not a direct damage-model feature."
        )
        st.info(
            "Research prototype trained on 30 district-event records; "
            "intervals are 90% conformal."
        )
else:
    st.info("Set the event conditions in the sidebar and select Predict damage.")
