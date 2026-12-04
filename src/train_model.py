"""Fit deployable branch models using the published pipeline's features."""

import json
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd
from scipy.optimize import minimize
from sklearn.linear_model import Ridge
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from src.data_loader import load_district, load_events, load_national


PACKAGE_ROOT = Path(__file__).resolve().parents[1]
RESULTS_PATH = PACKAGE_ROOT / "results" / "results.json"
OOF_PATH = PACKAGE_ROOT / "results" / "oof_predictions.csv"
MODEL_PATH = PACKAGE_ROOT / "models" / "flood_prediction.joblib"
BRANCH_A_EV = ["districts_hit_log"]
BRANCH_H_EV = ["rain_anom", "flood_area_log"]
BRANCH_A_DI = ["te_rel_district", "te_rel_province", "latitude", "longitude"]
BRANCH_H_DI = ["is_flash", "is_glof", "is_riverine"]


def _fit_ridge(features: np.ndarray, target: np.ndarray) -> Pipeline:
    return Pipeline(
        [("scaler", StandardScaler()), ("model", Ridge(alpha=1.0))]
    ).fit(features, target)


def _prepare_data() -> tuple[pd.DataFrame, pd.DataFrame]:
    districts = load_district().copy()
    events = load_events().copy()
    national = load_national().set_index("year")

    events["dur_days"] = (
        pd.to_datetime(events["end_date"]) - pd.to_datetime(events["start_date"])
    ).dt.days
    event_features = events.set_index("year")[["rainfall_above_avg_pct", "dur_days"]]

    districts["rain_anom"] = districts["year"].map(
        event_features["rainfall_above_avg_pct"]
    )
    districts["flood_area_log"] = np.log10(
        districts["year"].map(national["flooded_area_km2"])
    )
    districts["districts_hit_log"] = np.log10(
        districts["year"].map(national["districts_calamity_hit"])
    )
    flood_type = districts["flood_type"].str.lower()
    districts["is_flash"] = flood_type.str.contains("flash").astype(int)
    districts["is_glof"] = flood_type.str.contains("glof").astype(int)
    districts["is_riverine"] = (
        flood_type.str.contains("riverine") | flood_type.str.contains("inundation")
    ).astype(int)
    districts["year"] = districts["year"].astype(int)
    return districts, events


def _relative_encodings(
    districts: pd.DataFrame, residual: np.ndarray
) -> tuple[dict[str, float], dict[str, float]]:
    by_district: dict[str, float] = {}
    by_province: dict[str, float] = {}
    for key, values in pd.DataFrame(
        {"district": districts["district"].values, "residual": residual}
    ).groupby("district")["residual"]:
        by_district[str(key)] = float(values.sum() / (len(values) + 2.0))
    for key, values in pd.DataFrame(
        {"province": districts["province"].values, "residual": residual}
    ).groupby("province")["residual"]:
        by_province[str(key)] = float(values.sum() / (len(values) + 2.0))
    return by_district, by_province


def _sigmoid(values: np.ndarray) -> np.ndarray:
    return 1.0 / (1.0 + np.exp(-np.clip(values, -30, 30)))


def _fit_gate(
    district_branch: np.ndarray,
    hazard_branch: np.ndarray,
    rain: np.ndarray,
    target_gate: np.ndarray,
) -> tuple[np.ndarray, float, float]:
    """Fit the gate to reproduce LOEO branch weights across the available data."""
    rain_mean = float(np.mean(rain))
    rain_std = float(np.std(rain) + 1e-9)
    standardized_rain = (rain - rain_mean) / rain_std

    def objective(coefficients: np.ndarray) -> float:
        gate = _sigmoid(
            coefficients[0]
            + coefficients[1] * district_branch
            + coefficients[2] * hazard_branch
            + coefficients[3] * standardized_rain
        )
        return float(
            np.mean((gate - target_gate) ** 2) + 0.1 * np.mean(coefficients**2)
        )

    fit = minimize(objective, np.zeros(4), method="L-BFGS-B")
    if not fit.success:
        raise RuntimeError(f"Could not fit the attention gate: {fit.message}")
    return fit.x.astype(float), rain_mean, rain_std


def _conformal_quantile(
    observed_log: np.ndarray, predicted_log: np.ndarray, coverage: float = 0.90
) -> float:
    residuals = np.abs(observed_log - predicted_log)
    rank = min(int(np.ceil((len(residuals) + 1) * coverage)), len(residuals))
    return float(np.sort(residuals)[rank - 1])


def train_all() -> dict[str, Any]:
    """Fit full-data branch estimators and a gate; save and return artifacts."""
    if not RESULTS_PATH.exists():
        raise FileNotFoundError(
            f"Missing {RESULTS_PATH}. Run run_all.bat or run_all.sh first."
        )

    with RESULTS_PATH.open(encoding="utf-8") as results_file:
        published_results = json.load(results_file)
    if not OOF_PATH.exists():
        raise FileNotFoundError(
            f"Missing {OOF_PATH}. Run run_all.bat or run_all.sh first."
        )
    oof_data = pd.read_csv(OOF_PATH)

    districts, events = _prepare_data()
    if len(oof_data) != len(districts):
        raise ValueError("Published LOEO predictions do not match the district data.")
    national = load_national().set_index("year")
    artifacts: dict[str, Any] = {
        "seed": 42,
        "targets": {},
        "area_model": _fit_ridge(
            events[["rainfall_above_avg_pct", "dur_days"]].to_numpy(dtype=float),
            np.log10(
                events["year"].map(national["flooded_area_km2"]).to_numpy(dtype=float)
            ),
        ),
    }
    # Duration estimates flood extent, which supplies the published hazard feature
    # when no satellite-derived flood-area measurement is provided by the demo.
    for target_name in ("houses_damaged", "deaths"):
        observed_log = np.log1p(districts[target_name].to_numpy(dtype=float))
        event_medians = districts.assign(_ylog=observed_log).groupby("year")[
            "_ylog"
        ].median()
        event_median_rows = districts["year"].map(event_medians).to_numpy(dtype=float)
        residual = observed_log - event_median_rows
        enc_district, enc_province = _relative_encodings(districts, residual)

        encoded = districts.copy()
        encoded["te_rel_district"] = encoded["district"].map(enc_district).fillna(0.0)
        encoded["te_rel_province"] = encoded["province"].map(enc_province).fillna(0.0)
        event_rows = (
            encoded.sort_values("year")
            .groupby("year", as_index=False)
            .first()
        )

        event_model_district = _fit_ridge(
            event_rows[BRANCH_A_EV].to_numpy(dtype=float),
            event_medians.loc[event_rows["year"]].to_numpy(dtype=float),
        )
        event_model_hazard = _fit_ridge(
            event_rows[BRANCH_H_EV].to_numpy(dtype=float),
            event_medians.loc[event_rows["year"]].to_numpy(dtype=float),
        )
        relative_model_district = _fit_ridge(
            encoded[BRANCH_A_DI].to_numpy(dtype=float), residual
        )
        relative_model_hazard = _fit_ridge(
            encoded[BRANCH_H_DI].to_numpy(dtype=float), residual
        )

        oof_predictions = published_results[f"preds_{'houses' if target_name == 'houses_damaged' else 'deaths'}"]
        branch_district_oof = np.asarray(oof_predictions["branchA"], dtype=float)
        branch_hazard_oof = np.asarray(oof_predictions["branchH"], dtype=float)
        target_key = "houses" if target_name == "houses_damaged" else "deaths"
        observed_oof = np.asarray(
            published_results[f"oof_{target_key}_log"], dtype=float
        )
        if not (
            len(branch_district_oof)
            == len(branch_hazard_oof)
            == len(observed_oof)
            == len(districts)
        ):
            raise ValueError(
                f"Published LOEO predictions for {target_name} do not match the data."
            )
        if target_key == "houses":
            target_gate = oof_data["gate_to_A"].to_numpy(dtype=float)
        else:
            death_gate_by_event = published_results["gates_by_event_deaths"]
            target_gate = oof_data["year"].astype(int).astype(str).map(
                death_gate_by_event
            ).to_numpy(dtype=float)
        if len(target_gate) != len(branch_district_oof) or np.isnan(target_gate).any():
            raise ValueError(f"Published LOEO gate values are incomplete for {target_name}.")
        gate, gate_rain_mean, gate_rain_std = _fit_gate(
            branch_district_oof,
            branch_hazard_oof,
            oof_data["rain_anom"].to_numpy(dtype=float),
            target_gate,
        )
        published_gated_oof = np.asarray(
            published_results[f"preds_{target_key}"]["gated"], dtype=float
        )
        conformal_q = _conformal_quantile(observed_oof, published_gated_oof)

        shrinkage_rows = published_results.get(
            f"shrink_diag_{target_key}", []
        )
        if not shrinkage_rows:
            raise ValueError(f"Missing LOEO shrinkage values for {target_name}.")
        lambda_district = float(np.mean([row["lam_A"] for row in shrinkage_rows]))
        lambda_hazard = float(np.mean([row["lam_H"] for row in shrinkage_rows]))

        artifacts["targets"][target_name] = {
            "event_model_district": event_model_district,
            "event_model_hazard": event_model_hazard,
            "relative_model_district": relative_model_district,
            "relative_model_hazard": relative_model_hazard,
            "district_encoding": enc_district,
            "province_encoding": enc_province,
            "lambda_district": lambda_district,
            "lambda_hazard": lambda_hazard,
            "gate": gate,
            "gate_rain_mean": gate_rain_mean,
            "gate_rain_std": gate_rain_std,
            "conformal_q90": conformal_q,
            "target_mean_log": float(np.mean(observed_log)),
        }

    artifacts["mean_latitude"] = float(districts["latitude"].mean())
    artifacts["mean_longitude"] = float(districts["longitude"].mean())
    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(artifacts, MODEL_PATH)

    return {
        "artifacts": artifacts,
        "metrics": {
            "houses": published_results["houses"],
            "deaths": published_results["deaths"],
            "dataset": published_results["dataset"],
            "national": published_results["national"],
        },
    }
