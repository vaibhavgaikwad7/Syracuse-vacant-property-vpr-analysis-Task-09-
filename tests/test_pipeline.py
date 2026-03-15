"""Unit tests for the Syracuse Vacant Properties pipeline."""
from __future__ import annotations

import numpy as np
import pandas as pd

from src.process_data import clean_vacant_properties, SYR_LAT_MIN, SYR_LAT_MAX
from src.analyze_data import compute_summary_metrics, chi_square_neighborhood_vpr


def _make_raw(**overrides) -> pd.DataFrame:
    defaults = {
        "SBL": "001.-01-01.0",
        "PropertyAddress": "100 Main St",
        "Zip": 13205,
        "Owner": "Test Owner",
        "OwnerAddress": "100 Main St Syracuse, NY 13205",
        "Vacant": "Residential",
        "neighborhood": "Southside",
        "VPR_result": np.nan,
        "completion_date": np.nan,
        "completion_type_name": np.nan,
        "valid_until": np.nan,
        "VPR_valid": np.nan,
        "Latitude": 43.023,
        "Longitude": -76.148,
        "ObjectId": 1,
        "x": -8477000.0,
        "y": 5320000.0,
    }
    defaults.update(overrides)
    return pd.DataFrame([defaults])


def _make_multi() -> pd.DataFrame:
    rows = [
        {"SBL": "A", "PropertyAddress": "1 A St", "Zip": 13204,
         "Owner": "Own1", "OwnerAddress": "addr", "Vacant": "Residential",
         "neighborhood": "Westside", "VPR_result": "VPR - Valid / Year 1",
         "completion_date": "2025-01-10", "completion_type_name": "VPR Cert Issued - Plan A",
         "valid_until": "2026-01-10", "VPR_valid": "Y",
         "Latitude": 43.048, "Longitude": -76.168, "ObjectId": 1, "x": 0, "y": 0},
        {"SBL": "B", "PropertyAddress": "2 B St", "Zip": 13205,
         "Owner": "Own2", "OwnerAddress": "addr", "Vacant": "Commercial",
         "neighborhood": "Southside", "VPR_result": np.nan,
         "completion_date": np.nan, "completion_type_name": np.nan,
         "valid_until": np.nan, "VPR_valid": np.nan,
         "Latitude": 43.023, "Longitude": -76.148, "ObjectId": 2, "x": 0, "y": 0},
        {"SBL": "C", "PropertyAddress": "3 C St", "Zip": 13208,
         "Owner": "Own3", "OwnerAddress": "addr", "Vacant": "Residential",
         "neighborhood": "Northside", "VPR_result": "VPR - Valid / Year 2",
         "completion_date": "2024-06-01", "completion_type_name": "VPR Cert Issued - Plan B",
         "valid_until": "2025-06-01", "VPR_valid": "N",
         "Latitude": 43.078, "Longitude": -76.144, "ObjectId": 3, "x": 0, "y": 0},
    ]
    return pd.DataFrame(rows)


class TestCleanVacantProperties:
    def test_columns_renamed(self):
        cleaned = clean_vacant_properties(_make_raw())
        assert "address" in cleaned.columns
        assert "PropertyAddress" not in cleaned.columns
        assert "sbl" in cleaned.columns

    def test_projected_coords_dropped(self):
        cleaned = clean_vacant_properties(_make_raw())
        assert "x" not in cleaned.columns
        assert "y" not in cleaned.columns

    def test_property_type_title_case(self):
        cleaned = clean_vacant_properties(_make_raw(Vacant="residential"))
        assert cleaned.iloc[0]["property_type"] == "Residential"

    def test_zip_code_is_string(self):
        cleaned = clean_vacant_properties(_make_raw(Zip=13205))
        assert isinstance(cleaned.iloc[0]["zip_code"], str)
        assert cleaned.iloc[0]["zip_code"] == "13205"

    def test_out_of_bounds_dropped(self):
        df = pd.concat([
            _make_raw(SBL="GOOD", Latitude=43.05, Longitude=-76.15),
            _make_raw(SBL="BAD", Latitude=10.0, Longitude=-76.15),
        ], ignore_index=True)
        cleaned = clean_vacant_properties(df)
        assert len(cleaned) == 1

    def test_null_coords_dropped(self):
        cleaned = clean_vacant_properties(_make_raw(Latitude=np.nan))
        assert len(cleaned) == 0

    def test_duplicate_sbl_removed(self):
        row = _make_raw()
        df = pd.concat([row, row], ignore_index=True)
        cleaned = clean_vacant_properties(df)
        assert len(cleaned) == 1

    def test_has_vpr_derived(self):
        cleaned = clean_vacant_properties(
            _make_raw(VPR_result="VPR - Valid / Year 1"))
        assert cleaned.iloc[0]["has_vpr"] == True

        cleaned2 = clean_vacant_properties(_make_raw())
        assert cleaned2.iloc[0]["has_vpr"] == False

    def test_vpr_status_unregistered(self):
        cleaned = clean_vacant_properties(_make_raw())
        assert cleaned.iloc[0]["vpr_status"] == "Unregistered"

    def test_vpr_status_valid(self):
        cleaned = clean_vacant_properties(
            _make_raw(VPR_result="VPR - Valid / Year 1", VPR_valid="Y"))
        assert cleaned.iloc[0]["vpr_status"] == "Valid"

    def test_vpr_status_expired(self):
        cleaned = clean_vacant_properties(
            _make_raw(VPR_result="VPR - Valid / Year 1", VPR_valid="N"))
        assert cleaned.iloc[0]["vpr_status"] == "Expired"

    def test_vpr_tier_mapped(self):
        cleaned = clean_vacant_properties(
            _make_raw(VPR_result="VPR - Valid / Year 1"))
        assert cleaned.iloc[0]["vpr_tier"] == "Year 1"

    def test_completion_date_parsed(self):
        cleaned = clean_vacant_properties(
            _make_raw(completion_date="2025-06-15",
                      VPR_result="VPR - Valid / Year 1"))
        assert pd.api.types.is_datetime64_any_dtype(cleaned["completion_date"])

    def test_whitespace_stripped(self):
        cleaned = clean_vacant_properties(_make_raw(Owner="  Test Owner  "))
        assert cleaned.iloc[0]["owner"] == "Test Owner"


class TestSummaryMetrics:
    def test_keys_present(self):
        df = clean_vacant_properties(_make_multi())
        m = compute_summary_metrics(df)
        for key in ["total_properties", "vpr_unregistered", "vpr_valid",
                     "residential", "commercial"]:
            assert key in m

    def test_counts_add_up(self):
        df = clean_vacant_properties(_make_multi())
        m = compute_summary_metrics(df)
        assert m["residential"] + m["commercial"] == m["total_properties"]

    def test_vpr_unreg_bounded(self):
        df = clean_vacant_properties(_make_multi())
        m = compute_summary_metrics(df)
        assert 0 <= m["vpr_unregistered_pct"] <= 100


class TestChiSquare:
    def test_returns_expected_keys(self):
        df = clean_vacant_properties(_make_multi())
        result = chi_square_neighborhood_vpr(df)
        assert "chi2" in result
        assert "p_value" in result

    def test_p_value_bounded(self):
        df = clean_vacant_properties(_make_multi())
        result = chi_square_neighborhood_vpr(df)
        assert 0 <= result["p_value"] <= 1
