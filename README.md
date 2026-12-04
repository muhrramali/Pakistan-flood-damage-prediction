# Flood Damage Prediction for Pakistan — Code Package

Machine-learning code, data and reproducible results for the study
*"District-Level Flood Damage Prediction in Pakistan with Hierarchical Models
and Conformal Intervals"*.

Everything here is self-contained: the scripts use **relative paths** resolved
from the package folder, so you can move the folder anywhere and run it on
Windows, Linux or macOS without editing a single line.

---

## 1. Folder layout

```
Flood_AI_Code_Package/
├── app.py                    # Streamlit entry point
├── pages/                    # Home, data, predictor, performance, and about
├── src/                      # Data loading, training, and prediction API
├── models/                   # Joblib artifacts created by the Predictor
├── docs/                     # Urdu conference presentation and speaker guide
├── code/
│   ├── flood_eda.py          # Step 1 — EDA + 4 proposal charts
│   ├── flood_experiments.py  # Step 2 — FULL experiment pipeline (main script)
│   └── paper_figures.py      # Step 3 — journal figures from saved results
├── data/                     # input dataset (already extracted for you)
│   ├── pakistan_flood_damage_district_level.csv   # 21 districts x 6 events (30 rows)
│   ├── pakistan_flood_damage_national_2010_2025.csv # 16 national event-years
│   ├── pakistan_flood_damage_province_level.csv   # province-level records
│   ├── pakistan_flood_events_timeline.csv         # 5 major floods, UN appeals vs aid
├── results/                  # outputs produced by Step 2 (already included)
│   ├── results.json          # every metric reported in the paper
│   ├── oof_predictions.csv   # out-of-fold (LOEO) predictions for all models
│   ├── run_log.txt           # full console log of the published run
│   └── figs/                 # paper Figures 1-4 (300 dpi PNG)
├── eda_figures/              # outputs of Step 1 (proposal Figures 1-4)
├── requirements.txt
├── run_all.sh                # one-command reproduction (Linux/macOS)
└── run_all.bat               # one-command reproduction (Windows)
```

## 2. How to run

```bash
# (a) install dependencies  (Python 3.10+ recommended; tested on 3.12)
pip install -r requirements.txt

# (b) reproduce everything end-to-end
bash run_all.sh          # Windows: double-click run_all.bat  (or: python code\flood_experiments.py)
```

Each step can also be run individually — they are independent:

```bash
python code/flood_eda.py            # -> eda_figures/
python code/flood_experiments.py    # -> results/  (overwrites included results)
python code/paper_figures.py        # -> results/figs/ (needs results.json)
```

Deterministic: global seed 42; rerunning reproduces the published numbers.

## 3. What the main script (`flood_experiments.py`) implements

| # | Module | Where |
|---|--------|-------|
| 1 | Data assembly: district damage records joined with event duration, rainfall anomaly %, satellite flood extent, calamity-hit districts; flood-type one-hot; log-transformed magnitudes | Section 1 |
| 2 | **Hierarchical two-branch model** — event-level hazard and district-level relative components, fitted with the Ridge estimators in `flood_experiments.py` | Section 2-3 |
| 3 | **Attention-gated fusion** — softmax gate over the two branches, trained cross-fitted to avoid leakage | Section 4 |
| 4 | Baselines: Ridge, Random Forest, XGBoost, LightGBM, MLP, naive event means, naive district means | Section 5 |
| 5 | **Leave-One-Event-Out (LOEO)** validation over the 4 events (2010, 2011, 2022, 2025) | Section 6 |
| 6 | **Split conformal prediction** on LOEO residuals — 90% intervals, per-event empirical coverage | Section 7 |
| 7 | Statistics: Diebold-Mariano-style paired tests, variance decomposition, permutation importance | Section 8 |
| 8 | National-scale correlations (deaths vs rainfall r = 0.93; loss vs flooded area r = 0.66; aid/appeal ratios incl. 2025 = 0.70) | Section 9 |

Outputs → `results/results.json`, `results/oof_predictions.csv`, `results/run_log.txt`.

## 4. Headline results (seed 42, as published)

- For houses damaged, the training-set mean achieved log-scale MAE 0.94; the best
  learned model was XGBoost at 1.05.
- For deaths, the best flat models achieved within-event rank correlations of
  0.355 (Random Forest) and 0.516 (LightGBM); the abstract reports these
  approximately as 0.36-0.52.
- The gated model's pooled 90% conformal coverage was 0.90 for houses and 0.87
  for deaths. House coverage was 0.57 for the 2025 holdout event.
- National deaths and rainfall anomaly had Pearson r = 0.93.
- Cumulative 2010-2025 impact in the data: 8,764 deaths, ~94 M people affected,
  3.47 M houses destroyed, USD 56.2 B losses.

Full numbers: `results/results.json` and `results/run_log.txt`.

## 5. Notes

- The dataset is small (30 district-event rows), which limits generalization;
  results should be interpreted with the strong simple baseline in mind.
- SAR/social-media branches described in the proposal are future work
  (they require external imagery/queries); this package implements the fully
  reproducible tabular pipeline that the paper reports.
- If `results/` is deleted, everything is regenerated by `run_all.sh`.

## 6. Run the web GUI

Install the requirements and start the Streamlit conference demo from this
project folder:

```bash
pip install -r requirements.txt
streamlit run app.py
```

The sidebar provides Home, Data Explorer, Predictor, Model Performance, and
About pages. The original experiment scripts and their published results remain
available. The Predictor fits and caches deployable model artifacts on its first
use; it uses published LOEO gate weights and residuals to calibrate its gate and
90% interval.
The Predictor estimates flood extent from rainfall and duration because an
interactive satellite-derived area measurement is not part of its input form.
The `docs/` folder also contains an easy-Urdu conference slide deck and a
slide-by-slide presenter guide.
