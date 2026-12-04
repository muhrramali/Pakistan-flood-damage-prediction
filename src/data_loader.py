"""Load the project CSV datasets without retaining shared state."""

from pathlib import Path

import pandas as pd


def _read_dataset(filename: str) -> pd.DataFrame:
    data_dir = Path(__file__).resolve().parents[1] / "data"
    return pd.read_csv(data_dir / filename)


def load_district() -> pd.DataFrame:
    return _read_dataset("pakistan_flood_damage_district_level.csv")


def load_national() -> pd.DataFrame:
    return _read_dataset("pakistan_flood_damage_national_2010_2025.csv")


def load_events() -> pd.DataFrame:
    return _read_dataset("pakistan_flood_events_timeline.csv")


def load_province() -> pd.DataFrame:
    return _read_dataset("pakistan_flood_damage_province_level.csv")
