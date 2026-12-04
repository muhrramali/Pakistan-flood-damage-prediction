#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Paper figures generated from the actual experiment outputs (results.json +
oof_predictions.csv). English labels, 300 dpi, journal-style."""
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

import os

# Package-relative paths: <package_root>/results -> results/figs
PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(PKG, "results")
FIG = os.path.join(RES, "figs")
os.makedirs(FIG, exist_ok=True)

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 8.5,
    "axes.titlesize": 9,
    "axes.labelsize": 8.5,
    "axes.unicode_minus": False,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "grid.color": "#e6e6e6",
    "grid.linewidth": 0.6,
    "legend.frameon": False,
})

R = json.load(open(f"{RES}/results.json"))
oof = pd.read_csv(f"{RES}/oof_predictions.csv")
nat = pd.read_csv(os.path.join(PKG, "data", "pakistan_flood_damage_national_2010_2025.csv"))

EV_COLORS = {2010: "#4C72B0", 2011: "#DD8452", 2022: "#55A868", 2025: "#C44E52"}
EV_LABEL = {2010: "2010", 2011: "2011", 2022: "2022", 2025: "2025"}

MODEL_DISP = {
    "naive_mean": "Train mean", "naive_prov": "Province mean",
    "levelA": "Level\u2013admin", "levelH": "Level\u2013hazard",
    "branchA": "Branch A (admin)", "branchH": "Branch H (hazard)",
    "ens_mean": "Equal ensemble", "gated": "Gated fusion",
    "perf": "Perf.-weighted", "ridge": "Ridge (flat)", "rf": "Random forest",
    "xgboost": "XGBoost", "lightgbm": "LightGBM", "mlp": "MLP (flat)",
}
ORDER = ["naive_mean", "naive_prov", "levelA", "levelH", "branchA", "branchH",
         "ens_mean", "perf", "gated", "ridge", "rf", "xgboost", "lightgbm", "mlp"]

# ============================================================ Figure 1
fig, axes = plt.subplots(1, 2, figsize=(7.3, 2.9), constrained_layout=True)

ax = axes[0]
yrs = nat["year"].values
ax.bar(yrs, nat["deaths"], color="#88a7d1", edgecolor="white", linewidth=0.4,
       label="Reported deaths")
ax2 = ax.twinx()
ax2.plot(yrs, nat["rainfall_anomaly_pct"], color="#b2182b", lw=1.6, marker="o",
         ms=3, label="Rainfall anomaly (%)")
ax2.spines["right"].set_visible(True)
ax2.grid(False)
ax.set_xlabel("Year")
ax.set_ylabel("Deaths")
ax2.set_ylabel("Rainfall anomaly (%)", color="#b2182b")
ax2.tick_params(axis="y", colors="#b2182b")
ax.set_xticks([2010, 2012, 2014, 2016, 2018, 2020, 2022, 2024])
ax.annotate("2022", xy=(2022, nat.set_index("year").loc[2022, "deaths"]),
            xytext=(2016.6, 1550), fontsize=7.5,
            arrowprops=dict(arrowstyle="-", lw=0.6, color="#666666"))
ax.annotate("2025", xy=(2025, nat.set_index("year").loc[2025, "deaths"]),
            xytext=(2021.6, 820), fontsize=7.5,
            arrowprops=dict(arrowstyle="-", lw=0.6, color="#666666"))
h1, l1 = ax.get_legend_handles_labels()
h2, l2 = ax2.get_legend_handles_labels()
ax.legend(h1 + h2, l1 + l2, loc="upper left", fontsize=7)
ax.set_title("(a) National event-year totals, 2010\u20132025")

ax = axes[1]
evs = [2010, 2011, 2022, 2025]
rng = np.random.default_rng(7)
for e in evs:
    v = np.log10(oof.loc[oof["year"] == e, "houses_damaged"].values)
    x = e + rng.uniform(-0.16, 0.16, size=len(v))
    ax.scatter(x, v, s=22, color=EV_COLORS[e], alpha=0.85, edgecolor="white",
               linewidth=0.4, zorder=3)
med = [np.median(np.log10(oof.loc[oof["year"] == e, "houses_damaged"].values))
       for e in evs]
ax.plot(evs, med, color="#333333", lw=1.0, ls="--", marker="_", ms=14,
        zorder=2, label="Event median")
ax.set_xticks(evs)
ax.set_xticklabels([f"{e}\n(n={int((oof['year'] == e).sum())})" for e in evs])
ax.set_ylabel("log$_{10}$ houses damaged")
ax.legend(loc="lower left", fontsize=7)
ax.set_title("(b) District-level damage records by event")
fig.savefig(f"{FIG}/fig1_overview.png", dpi=300)
plt.close(fig)

# ============================================================ Figure 2
fig, axes = plt.subplots(1, 2, figsize=(7.3, 3.35), constrained_layout=True)

def scatter_panel(ax, obs_col, pred_col, q_col, ticks, title, note):
    obs = oof[obs_col].values
    pred = oof[pred_col].values
    q = oof[q_col].values
    lo, hi = np.min(np.concatenate([obs, pred, pred - q, pred + q])) - 0.4, \
             np.max(np.concatenate([obs, pred, pred + q])) + 0.4
    for e in evs:
        m = oof["year"].values == e
        ax.errorbar(obs[m], pred[m], yerr=q[m], fmt="o", ms=4.5, lw=0.9,
                    color=EV_COLORS[e], ecolor=EV_COLORS[e], elinewidth=0.9,
                    capsize=2, alpha=0.9, zorder=3, label=EV_LABEL[e])
    lims = [lo, hi]
    ax.plot(lims, lims, color="#333333", lw=0.9, zorder=1)
    ax.fill_between(lims, [lims[0] - 2.59, lims[1] - 2.59],
                    [lims[0] + 2.59, lims[1] + 2.59], color="#bbbbbb", alpha=0.25,
                    lw=0, zorder=0)
    ax.set_xlim(lims); ax.set_ylim(lims)
    ax.set_xticks(ticks[0]); ax.set_yticks(ticks[0])
    ax.set_xticklabels(ticks[1]); ax.set_yticklabels(ticks[1])
    ax.set_xlabel("Observed")
    ax.set_ylabel("Predicted (gated fusion)")
    ax.set_title(title)
    ax.text(0.03, 0.97, note, transform=ax.transAxes, fontsize=7,
            va="top", ha="left")
    ax.legend(loc="lower right", fontsize=7, title="Event", title_fontsize=7)

scatter_panel(
    axes[0], "houses_damaged_log", "predlog_h_gated", "q_fold_houses",
    [[np.log1p(v) for v in [100, 1000, 10000, 100000]], ["10$^2$", "10$^3$", "10$^4$", "10$^5$"]],
    "(a) Houses damaged (LOEO)",
    "R$^2_{log}$ = \u22121.54\nSMAPE = 112.6%\nCoverage = 0.90")
scatter_panel(
    axes[1], "deaths_log", "predlog_d_gated", "q_fold_deaths",
    [[np.log1p(v) for v in [10, 30, 100, 300]], ["10", "30", "100", "300"]],
    "(b) Deaths (LOEO)",
    "R$^2_{log}$ = \u22120.03\nSMAPE = 39.5%\nCoverage = 0.87")
fig.savefig(f"{FIG}/fig2_loeo_scatter.png", dpi=300)
plt.close(fig)

# ============================================================ Figure 3
fig, axes = plt.subplots(1, 2, figsize=(7.3, 3.7), constrained_layout=True, sharey=True)

for ax, tgt, ttl in [(axes[0], "houses", "(a) Houses damaged"),
                     (axes[1], "deaths", "(b) Deaths")]:
    maes = [R[tgt][m]["mae_log"] for m in ORDER]
    folds = [R[tgt][m]["fold_mae_log"] for m in ORDER]
    y = np.arange(len(ORDER))
    for i, fv in enumerate(folds):
        ax.scatter(fv, np.full(len(fv), i) + rng.uniform(-0.13, 0.13, len(fv)),
                   s=13, color="#9bb7d4", zorder=2)
    ax.scatter(maes, y, s=34, color="#1f5fb4", zorder=3, label="Pooled MAE")
    for i, fv in enumerate(folds):
        ax.plot([min(fv), max(fv)], [i, i], color="#c9d7e8", lw=1.4, zorder=1)
    ax.set_yticks(y)
    ax.set_yticklabels([MODEL_DISP[m] for m in ORDER], fontsize=7.5)
    ax.invert_yaxis()
    ax.set_xlabel("MAE on the log scale (LOEO)")
    ax.set_title(ttl)
axes[0].legend(loc="lower right", fontsize=7)
fig.savefig(f"{FIG}/fig3_model_comparison.png", dpi=300)
plt.close(fig)

# ============================================================ Figure 4
fig, axes = plt.subplots(1, 2, figsize=(7.3, 3.0), constrained_layout=True)

ax = axes[0]
sdh = R["shrink_diag_houses"]; sdd = R["shrink_diag_deaths"]
evs = [2010, 2011, 2022, 2025]
x = np.arange(4)
w = 0.19
ax.bar(x - 1.5 * w, [s["lam_A"] for s in sdh], w, color="#88a7d1",
       label="\u03bb$_A$ (houses)")
ax.bar(x - 0.5 * w, [s["lam_H"] for s in sdh], w, color="#1f5fb4",
       label="\u03bb$_H$ (houses)")
ax.bar(x + 0.5 * w, [s["lam_A"] for s in sdd], w, color="#e8a09a",
       label="\u03bb$_A$ (deaths)")
ax.bar(x + 1.5 * w, [s["lam_H"] for s in sdd], w, color="#b2182b",
       label="\u03bb$_H$ (deaths)")
ax.set_xticks(x); ax.set_xticklabels([str(e) for e in evs])
ax.set_xlabel("Holdout event")
ax.set_ylim(0, 1.0)
ax.set_ylabel("Shrinkage of district modifier")
ax.legend(fontsize=6.5, ncol=2, loc="upper right")
ax.set_title("(a) Learned shrinkage of the two branches")

ax = axes[1]
cov_h = [R["houses"]["gated"]["coverage_by_event"][str(e)] for e in evs]
cov_d = [R["deaths"]["gated"]["coverage_by_event"][str(e)] for e in evs]
q_h = [R["houses"]["gated"]["conformal"][str(e)] for e in evs]
q_d = [R["deaths"]["gated"]["conformal"][str(e)] for e in evs]
ax.bar(x - 0.19, cov_h, 0.38, color="#88a7d1", label="Houses")
ax.bar(x + 0.19, cov_d, 0.38, color="#e8a09a", label="Deaths")
ax.axhline(0.9, color="#333333", lw=1.0, ls="--")
ax.text(3.42, 0.915, "nominal 90%", fontsize=6.5, ha="right")
ax.set_xticks(x); ax.set_xticklabels([str(e) for e in evs])
ax.set_xlabel("Holdout event")
ax.set_ylim(0, 1.12)
ax.set_ylabel("Empirical coverage")
axr = ax.twinx()
axr.plot(x, q_h, "o--", color="#1f5fb4", ms=4, lw=1.0, label="q (houses)")
axr.plot(x, q_d, "s--", color="#b2182b", ms=4, lw=1.0, label="q (deaths)")
axr.set_ylabel("Conformal quantile q (log units)")
axr.grid(False)
axr.set_ylim(0, 3.2)
h1, l1 = ax.get_legend_handles_labels()
h2, l2 = axr.get_legend_handles_labels()
ax.legend(h1 + h2, l1 + l2, fontsize=6.5, ncol=2, loc="lower left")
ax.set_title("(b) LOEO-conformal coverage and interval scale")
fig.savefig(f"{FIG}/fig4_gate_uncertainty.png", dpi=300)
plt.close(fig)

print("Figures written to", FIG)
for f in sorted(os.listdir(FIG)):
    print(" -", f)
