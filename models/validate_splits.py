"""Evaluate a fixed Ridge model under three outer validation designs."""
from itertools import permutations
from pathlib import Path
import math

import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge
from sklearn.model_selection import GroupKFold, KFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).parent / "reproduction"
DATA = ROOT / "data"
OUT = ROOT / "validation_results"
OUT.mkdir(exist_ok=True)
district = pd.read_csv(DATA / "pakistan_flood_damage_district_level.csv")
national = pd.read_csv(DATA / "pakistan_flood_damage_national_2010_2025.csv")
timeline = pd.read_csv(DATA / "pakistan_flood_events_timeline.csv")
data = district.merge(national[["year", "flooded_area_km2", "districts_calamity_hit"]],
                      on="year", validate="many_to_one")
data = data.merge(timeline[["year", "rainfall_above_avg_pct"]], on="year",
                  validate="many_to_one")
features = data[["latitude", "longitude", "rainfall_above_avg_pct"]].copy()
features["log_area"] = np.log10(data["flooded_area_km2"])
features["log_hit"] = np.log10(data["districts_calamity_hit"])
district_keys = data["province"] + "/" + data["district"]
years = sorted(data["year"].unique())
splits = {
    "random_rows": list(KFold(4, shuffle=True, random_state=42).split(features)),
    "unseen_district": list(GroupKFold(4).split(features, groups=district_keys)),
    "unseen_event": list(GroupKFold(4).split(features, groups=data["year"])),
    "forward_event": [(np.flatnonzero(data["year"] < year),
                       np.flatnonzero(data["year"] == year)) for year in years[1:]],
}

def fitted_ridge(train, target):
    return make_pipeline(StandardScaler(), Ridge(alpha=1)).fit(
        features.iloc[train], target[train])

point_rows = []
interval_rows = []
for outcome in ("houses_damaged", "deaths"):
    target = np.log1p(data[outcome].to_numpy())
    for design, folds in splits.items():
        for fold, (train, test) in enumerate(folds, 1):
            ridge = fitted_ridge(train, target).predict(features.iloc[test])
            for row, prediction in zip(test, ridge):
                point_rows.extend([
                    (outcome, design, fold, row, target[row], prediction, "ridge"),
                    (outcome, design, fold, row, target[row], target[train].mean(), "mean"),
                ])

    for test_year, calibration_year in permutations(years, 2):
        train = np.flatnonzero(~data["year"].isin([test_year, calibration_year]))
        calibration = np.flatnonzero(data["year"] == calibration_year)
        test = np.flatnonzero(data["year"] == test_year)
        model = fitted_ridge(train, target)
        residuals = np.abs(target[calibration] - model.predict(features.iloc[calibration]))
        rank = math.ceil((len(residuals) + 1) * 0.90)
        radius = np.sort(residuals)[rank - 1] if rank <= len(residuals) else np.inf
        errors = np.abs(target[test] - model.predict(features.iloc[test]))
        interval_rows.append((outcome, test_year, calibration_year, len(calibration),
                              len(test), radius, (errors <= radius).sum()))

points = pd.DataFrame(point_rows, columns=[
    "outcome", "design", "fold", "row", "observed_log", "predicted_log", "model"])
points["absolute_error"] = (points["observed_log"] - points["predicted_log"]).abs()
points.to_csv(OUT / "point_predictions.csv", index=False)
summary = points.groupby(["outcome", "design", "model"])["absolute_error"].mean()
summary.rename("mae_log").to_csv(OUT / "point_summary.csv")
intervals = pd.DataFrame(interval_rows, columns=[
    "outcome", "test_year", "calibration_year", "n_calibration", "n_test",
    "log_radius", "n_covered"])
intervals.to_csv(OUT / "disjoint_interval_diagnostics.csv", index=False)
print(summary.to_string())
print(intervals.to_string(index=False))
