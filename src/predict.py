"""Prediction API for the Streamlit conference demo."""

from typing import Any

import joblib
import numpy as np

from src.train_model import MODEL_PATH, _sigmoid, train_all


def _load_artifacts() -> dict[str, Any]:
    if not MODEL_PATH.exists():
        train_all()
    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            f"Model artifacts were not created at {MODEL_PATH}."
        )
    return joblib.load(MODEL_PATH)


def predict_damage(
    rain_anom_pct: float,
    duration_days: int,
    districts_hit: int,
    flood_type: str,
    *,
    artifacts: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Estimate total houses damaged across affected districts."""
    if not 0 <= rain_anom_pct <= 300:
        raise ValueError("Rainfall anomaly must be between 0 and 300 percent.")
    if not 0 <= duration_days <= 90:
        raise ValueError("Duration must be between 0 and 90 days.")
    if not 1 <= districts_hit <= 30:
        raise ValueError("Districts hit must be between 1 and 30.")

    artifacts = artifacts or _load_artifacts()
    model = artifacts["targets"]["houses_damaged"]
    flood_kind = flood_type.strip().lower()
    hazard_flags = np.asarray(
        [[
            int("flash" in flood_kind),
            int("glof" in flood_kind),
            int("riverine" in flood_kind or "inundation" in flood_kind),
        ]],
        dtype=float,
    )
    rain = float(rain_anom_pct)
    hit_log = float(np.log10(districts_hit))
    area_log = float(
        artifacts["area_model"].predict(
            np.asarray([[rain, float(duration_days)]])
        )[0]
    )
    district_event_log = float(
        model["event_model_district"].predict(np.asarray([[hit_log]]))[0]
    )
    hazard_event_log = float(
        model["event_model_hazard"].predict(np.asarray([[rain, area_log]]))[0]
    )

    district_features = np.asarray(
        [[
            0.0,
            0.0,
            artifacts["mean_latitude"],
            artifacts["mean_longitude"],
        ]],
        dtype=float,
    )
    district_relative_log = float(
        model["relative_model_district"].predict(district_features)[0]
    )
    hazard_relative_log = float(
        model["relative_model_hazard"].predict(hazard_flags)[0]
    )
    district_log = (
        district_event_log + model["lambda_district"] * district_relative_log
    )
    hazard_log = hazard_event_log + model["lambda_hazard"] * hazard_relative_log

    standardized_rain = (
        rain - model["gate_rain_mean"]
    ) / model["gate_rain_std"]
    gate_weight = float(
        _sigmoid(
            np.asarray(
                [
                    model["gate"][0]
                    + model["gate"][1] * district_log
                    + model["gate"][2] * hazard_log
                    + model["gate"][3] * standardized_rain
                ]
            )
        )[0]
    )
    final_log = gate_weight * district_log + (1.0 - gate_weight) * hazard_log
    multiplier = float(districts_hit)

    def total_damage(log_prediction: float) -> int:
        per_district = max(float(np.expm1(log_prediction)), 0.0)
        return int(round(per_district * multiplier))

    q90 = float(model["conformal_q90"])
    interval = [
        total_damage(final_log - q90),
        total_damage(final_log + q90),
    ]
    return {
        "hazard_branch": total_damage(hazard_log),
        "district_branch": total_damage(district_log),
        "gate_weight": round(gate_weight, 3),
        "final_prediction": total_damage(final_log),
        "interval_90": interval,
    }
