"""Published model evaluation results and figures."""

import streamlit as st

from src.ui_helpers import cached_results, project_root


st.title("Model Performance")
results = cached_results()

st.subheader("Summary of the published evaluation")
houses = results["houses"]
deaths = results["deaths"]
pooled_columns = st.columns(3)
pooled_columns[0].metric(
    "Houses baseline MAE (log)", f"{houses['naive_mean']['mae_log']:.2f}"
)
pooled_columns[1].metric(
    "Best learned houses MAE (log)",
    f"{min(houses[name]['mae_log'] for name in ('ridge', 'rf', 'xgboost', 'lightgbm', 'mlp')):.2f}",
)
pooled_columns[2].metric(
    "2025 houses coverage",
    f"{houses['gated']['coverage_by_event']['2025']:.0%}",
)
st.caption(
    "The training-set mean is the stronger houses-damaged baseline in these "
    "LOEO results; aggregate performance does not imply reliable transfer to each event."
)
coverage_columns = st.columns(2)
coverage_columns[0].metric("Gated houses pooled coverage", f"{houses['gated']['coverage90']:.0%}")
coverage_columns[1].metric("Gated deaths pooled coverage", f"{deaths['gated']['coverage90']:.0%}")

st.subheader("LOEO metrics")
metric_names = {
    "mae_log": "MAE (log)",
    "rmse_log": "RMSE (log)",
    "r2_log": "R² (log)",
}
target_tabs = st.tabs(["Houses damaged", "Deaths"])
for target_name, tab in zip(("houses", "deaths"), target_tabs):
    with tab:
        rows = []
        for model_name, metrics in results[target_name].items():
            row = {"Model": model_name}
            row.update(
                {
                    label: metrics[key]
                    for key, label in metric_names.items()
                    if key in metrics
                }
            )
            rows.append(row)
        st.dataframe(rows, width="stretch", hide_index=True)

st.subheader("Journal figures")
figure_dir = project_root() / "results" / "figs"
figure_names = [
    "fig1_overview.png",
    "fig2_loeo_scatter.png",
    "fig3_model_comparison.png",
    "fig4_gate_uncertainty.png",
]
figure_columns = st.columns(2)
for index, filename in enumerate(figure_names):
    with figure_columns[index % 2]:
        path = figure_dir / filename
        if path.exists():
            st.image(str(path), caption=filename.replace("_", " "), width="stretch")
        else:
            st.warning(f"Figure not found: {filename}")

st.subheader("Gate weights by held-out event")
gate_values = results["gates_by_event_deaths"]
st.dataframe(
    [
        {"Event": year, "Weight toward district branch": value}
        for year, value in gate_values.items()
    ],
    width="stretch",
    hide_index=True,
)
st.caption("Gate weights shown are the published death-model weights from results.json.")

st.subheader("Per-event conformal coverage")
coverage_rows = []
for target_name in ("houses", "deaths"):
    coverage = results[target_name]["gated"]["coverage_by_event"]
    for year, value in coverage.items():
        coverage_rows.append(
            {"Target": target_name.replace("_", " ").title(), "Event": year, "Coverage": value}
        )
st.dataframe(coverage_rows, width="stretch", hide_index=True)

st.subheader("National correlations")
national = results["national"]
correlations = [
    {
        "Relationship": "Deaths vs. rainfall anomaly",
        "Pearson r": national["pearson_deaths_rain"],
    },
    {
        "Relationship": "Economic loss vs. flooded area",
        "Pearson r": national["pearson_loss_area"],
    },
]
st.dataframe(correlations, width="stretch", hide_index=True)
