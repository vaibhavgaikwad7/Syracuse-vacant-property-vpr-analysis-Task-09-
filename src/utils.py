"""Shared paths and helper functions for the Syracuse Vacant Properties project."""
from __future__ import annotations

from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
FIGURES_DIR = PROJECT_ROOT / "outputs" / "figures"
REPORTS_DIR = PROJECT_ROOT / "outputs" / "reports"

ALL_DIRS = [RAW_DIR, PROCESSED_DIR, FIGURES_DIR, REPORTS_DIR]


def ensure_directories() -> None:
    for path in ALL_DIRS:
        path.mkdir(parents=True, exist_ok=True)


def load_raw_data(filename: str = "vacant_properties.csv") -> pd.DataFrame:
    path = RAW_DIR / filename
    if not path.exists():
        raise FileNotFoundError(
            f"Expected raw dataset at {path}. "
            "Download the CSV from data.syr.gov or run fetch_data.py."
        )
    return pd.read_csv(path, encoding="utf-8-sig")


def load_processed_data(filename: str = "vacant_properties_clean.csv") -> pd.DataFrame:
    path = PROCESSED_DIR / filename
    if not path.exists():
        raise FileNotFoundError(
            f"Expected cleaned dataset at {path}. Run process_data.py first."
        )
    return pd.read_csv(path, parse_dates=["completion_date"])


def save_processed_data(
    df: pd.DataFrame, filename: str = "vacant_properties_clean.csv"
) -> Path:
    ensure_directories()
    path = PROCESSED_DIR / filename
    df.to_csv(path, index=False)
    return path
