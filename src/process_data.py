"""Clean and enrich the raw Syracuse Vacant Properties CSV.

Pipeline steps
--------------
1. Rename columns to snake_case for consistency.
2. Strip text fields.
3. Parse dates, coerce numeric lat/lon.
4. Validate geographic bounds (Syracuse bounding box).
5. Drop exact-duplicate SBL rows.
6. Add derived columns for downstream analysis.
7. Write cleaned CSV to data/processed/.

Run:
    python src/process_data.py
"""
from __future__ import annotations

import numpy as np
import pandas as pd

try:
    from .utils import ensure_directories, load_raw_data, save_processed_data
except ImportError:
    from utils import ensure_directories, load_raw_data, save_processed_data

# Rough bounding box for the City of Syracuse
SYR_LAT_MIN, SYR_LAT_MAX = 42.96, 43.12
SYR_LON_MIN, SYR_LON_MAX = -76.22, -76.06

# Column rename map: portal names → clean snake_case
COLUMN_MAP = {
    "SBL": "sbl",
    "PropertyAddress": "address",
    "Zip": "zip_code",
    "Owner": "owner",
    "OwnerAddress": "owner_address",
    "Vacant": "property_type",
    "neighborhood": "neighborhood",
    "VPR_result": "vpr_result",
    "completion_date": "completion_date",
    "completion_type_name": "vpr_plan",
    "valid_until": "vpr_valid_until",
    "VPR_valid": "vpr_valid",
    "Latitude": "latitude",
    "Longitude": "longitude",
    "ObjectId": "object_id",
}

# Columns to drop (projected coordinates — we keep lat/lon)
DROP_COLS = ["x", "y"]


def clean_vacant_properties(df: pd.DataFrame) -> pd.DataFrame:
    """Return a cleaned, enriched copy of *df*."""
    out = df.copy()

    # ── 1. Drop projected coords, rename ─────────────────────────────────
    for col in DROP_COLS:
        if col in out.columns:
            out = out.drop(columns=col)

    out = out.rename(columns=COLUMN_MAP)

    # ── 2. Text cleanup ──────────────────────────────────────────────────
    text_cols = ["address", "owner", "owner_address", "property_type",
                 "neighborhood", "vpr_result", "vpr_plan", "vpr_valid"]
    for col in text_cols:
        if col in out.columns:
            out[col] = out[col].astype(str).str.strip()
            out.loc[out[col].isin(["nan", "None", ""]), col] = np.nan

    if "property_type" in out.columns:
        out["property_type"] = out["property_type"].str.title()

    if "zip_code" in out.columns:
        out["zip_code"] = out["zip_code"].astype(str).str.strip().str[:5]

    # ── 3. Date / numeric coercion ───────────────────────────────────────
    for datecol in ["completion_date", "vpr_valid_until"]:
        if datecol in out.columns:
            out[datecol] = pd.to_datetime(out[datecol], errors="coerce")

    for col in ["latitude", "longitude"]:
        if col in out.columns:
            out[col] = pd.to_numeric(out[col], errors="coerce")

    # ── 4. Geographic validation ─────────────────────────────────────────
    if {"latitude", "longitude"}.issubset(out.columns):
        geo_invalid = (
            out["latitude"].isna()
            | out["longitude"].isna()
            | (out["latitude"] < SYR_LAT_MIN)
            | (out["latitude"] > SYR_LAT_MAX)
            | (out["longitude"] < SYR_LON_MIN)
            | (out["longitude"] > SYR_LON_MAX)
        )
        n_bad = geo_invalid.sum()
        if n_bad:
            print(f"  ⚠  Dropped {n_bad} rows with missing/invalid coordinates")
            out = out[~geo_invalid]

    # ── 5. Deduplication on SBL (parcel ID) ──────────────────────────────
    if "sbl" in out.columns:
        n_before = len(out)
        out = out.drop_duplicates(subset=["sbl"], keep="last")
        n_dupes = n_before - len(out)
        if n_dupes:
            print(f"  ⚠  Removed {n_dupes} duplicate SBL rows")

    # ── 6. Derived columns ───────────────────────────────────────────────

    # VPR registration status
    out["has_vpr"] = out["vpr_result"].notna()

    # VPR compliance status (3-level)
    conditions = [
        out["vpr_valid"].eq("Y"),
        out["vpr_valid"].eq("N"),
        out["vpr_result"].isna(),
    ]
    labels = ["Valid", "Expired", "Unregistered"]
    out["vpr_status"] = np.select(conditions, labels, default="Unknown")

    # Completion year/month for temporal analysis
    if "completion_date" in out.columns:
        out["completion_year"] = out["completion_date"].dt.year
        out["completion_month"] = (
            out["completion_date"].dt.to_period("M").astype(str)
        )
        out.loc[out["completion_date"].isna(), "completion_month"] = np.nan

    # VPR registration year tier
    vpr_year_map = {
        "VPR - Valid / Year 1": "Year 1",
        "VPR - Valid / Year 2": "Year 2",
        "VPR - Valid / Year 3": "Year 3",
        "VPR - Valid / Year 4+": "Year 4+",
        "VPR - Terminated": "Terminated",
        "VPR - Due": "Due",
    }
    out["vpr_tier"] = out["vpr_result"].map(vpr_year_map).fillna("None")

    # ── 7. Sort ──────────────────────────────────────────────────────────
    sort_cols = [c for c in ["zip_code", "neighborhood", "address"]
                 if c in out.columns]
    out = out.sort_values(sort_cols).reset_index(drop=True)

    return out


def print_cleaning_summary(raw: pd.DataFrame, clean: pd.DataFrame) -> None:
    print(f"\n  Cleaning summary")
    print(f"  ────────────────────────────────")
    print(f"  Rows in raw file   : {len(raw):>6,}")
    print(f"  Rows after cleaning: {len(clean):>6,}")
    print(f"  Unique ZIP codes   : {clean['zip_code'].nunique()}")
    print(f"  Unique neighborhoods: {clean['neighborhood'].nunique()}")
    print(f"  VPR registered     : {clean['has_vpr'].sum()} "
          f"({clean['has_vpr'].mean()*100:.1f}%)")
    print(f"  VPR unregistered   : {(~clean['has_vpr']).sum()} "
          f"({(~clean['has_vpr']).mean()*100:.1f}%)")
    print()


if __name__ == "__main__":
    ensure_directories()
    raw_df = load_raw_data()
    clean_df = clean_vacant_properties(raw_df)
    out_path = save_processed_data(clean_df)
    print_cleaning_summary(raw_df, clean_df)
    print(f"  ✓ Saved → {out_path}\n")
