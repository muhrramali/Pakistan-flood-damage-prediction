"""Conference-demo home page."""

import matplotlib.pyplot as plt
import streamlit as st

from src.ui_helpers import cached_results


st.title(
    "District-Level Flood Damage Prediction in Pakistan with Hierarchical "
    "Models and Conformal Intervals"
)
st.write(
    "District-level flood damage figures can guide relief appeals and resource "
    "allocation, but official estimates may take weeks or months to finalize. "
    "This study tests how much damage can be estimated from event-level hazard "
    "and administrative data, and how uncertainty can be quantified. It compares "
    "14 models on 30 district-event records using leave-one-event-out validation. "
    "The results emphasize the strength of simple baselines and the limits of "
    "current district-level data."
)

results = cached_results()
totals = results["dataset"]["cumulative"]
kpi_columns = st.columns(4)
kpi_columns[0].metric("Cumulative deaths", f"{totals['deaths']:,}")
kpi_columns[1].metric(
    "People affected", f"~{totals['affected_m']:.0f}M"
)
kpi_columns[2].metric("Houses destroyed", f"{totals['houses_destroyed'] / 1e6:.2f}M")
kpi_columns[3].metric("Economic losses", f"USD {totals['loss_usd_b']:.1f}B")
st.caption("Cumulative impacts reported in the 2010–2025 national dataset.")

st.subheader("Model architecture")
figure, axis = plt.subplots(figsize=(11, 3.3))
axis.set_xlim(0, 11)
axis.set_ylim(0, 3.3)
axis.axis("off")
boxes = [
    (0.25, 1.15, 2.15, 1.1, "Event-level hazard\nrainfall, flood extent"),
    (0.25, 0.0, 2.15, 1.0, "District-level relative\nflood type, geography"),
    (3.4, 1.15, 2.15, 1.1, "Hazard branch\nX: hazard features"),
    (3.4, 0.0, 2.15, 1.0, "District branch\nA: relative features"),
    (6.45, 0.62, 1.7, 1.05, "Attention\nGate"),
    (9.0, 0.62, 1.7, 1.05, "Damage estimate\n+ 90% interval"),
]
for x, y, width, height, label in boxes:
    axis.text(
        x + width / 2,
        y + height / 2,
        label,
        ha="center",
        va="center",
        fontsize=9,
        bbox={"boxstyle": "round,pad=0.5", "facecolor": "#eaf2f8", "edgecolor": "#2673a6"},
    )
for start, end in [
    ((2.5, 1.7), (3.3, 1.7)),
    ((2.5, 0.5), (3.3, 0.5)),
    ((5.65, 1.7), (6.35, 1.35)),
    ((5.65, 0.5), (6.35, 0.95)),
    ((8.25, 1.15), (8.9, 1.15)),
]:
    axis.annotate("", xy=end, xytext=start, arrowprops={"arrowstyle": "->", "lw": 1.5})
st.pyplot(figure, clear_figure=True)
plt.close(figure)
