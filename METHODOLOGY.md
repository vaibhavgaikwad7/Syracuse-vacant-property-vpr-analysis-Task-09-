# Methodology

## Analytical Goal

Produce a transparent, reproducible analysis of vacant-property patterns in Syracuse using the city's official open data, with a focus on VPR (Vacant Property Registration) compliance and geographic concentration.

## 1. Data Acquisition

The dataset was downloaded as a CSV export from the City of Syracuse Open Data Portal (Vacant Properties, dataset ID `c23882a4f7904747ab7a4cab637d912d_0`). The portal is ArcGIS-backed and contains 1,441 records at time of download. An optional `fetch_data.py` script is included for future live refreshes.

## 2. Data Cleaning

The cleaning pipeline (`src/process_data.py`) performs:

1. Column renaming from portal format to snake_case.
2. Text normalisation (strip whitespace, title-case property type).
3. Date and numeric type coercion with error handling.
4. Geographic bounding-box validation — 6 rows dropped for missing/invalid coordinates.
5. Deduplication on SBL (tax parcel identifier).
6. Derived columns: `has_vpr`, `vpr_status` (Unregistered / Valid / Expired), `vpr_tier`, temporal fields.

## 3. Exploratory Data Analysis

EDA is documented in `notebooks/01_exploration.ipynb` and covers data shape, VPR status distribution, ZIP/neighbourhood counts, property type breakdown, spatial scatter, and cross-tabulation of neighbourhood × VPR status.

## 4. Statistical Analysis

**Chi-square test of independence** applied to the neighbourhood × VPR status contingency table. Tests whether compliance rates differ significantly across neighbourhoods vs. being uniformly distributed.

**Concentration analysis** quantifies how many ZIP codes are needed to reach 80% of all vacant properties — a Pareto-style metric for resource prioritisation.

## 5. Visualisation

10 charts generated with matplotlib, each designed for a non-technical audience. Consistent colour coding: red = unregistered, orange = expired, green = valid.

## 6. Reporting

`build_report.py` produces a structured narrative Markdown report with executive summary, tabular breakdowns, interpretation, recommendations, and limitations.

## 7. LLM Usage Disclosure

This project was developed with assistance from Claude (Anthropic) for code generation, documentation drafting, and analytical design. All outputs are computed deterministically from the data. No LLM was used to generate or interpret numerical results at runtime.
