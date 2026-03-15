# Technical Documentation

## Architecture

```
portal CSV → process_data.py → cleaned CSV → analyze_data.py → 10 charts + metrics JSON
                                              build_report.py → Markdown report
```

## Core Scripts

| Script | Purpose |
|---|---|
| `src/utils.py` | Shared path constants and I/O helpers |
| `src/fetch_data.py` | Optional live-data downloader from Syracuse ArcGIS portal |
| `src/process_data.py` | Column renaming, text cleanup, date/numeric coercion, geographic validation, deduplication, derived columns |
| `src/analyze_data.py` | 10 chart functions, summary metrics, chi-square test |
| `src/build_report.py` | Stakeholder-facing Markdown report with tables and narrative |

## Cleaning Pipeline Detail

1. Drop projected coordinates (`x`, `y`) — lat/lon is sufficient.
2. Rename all columns to snake_case via `COLUMN_MAP`.
3. Strip whitespace from text fields; replace "nan"/"None" strings with actual NaN.
4. Title-case `property_type`; truncate `zip_code` to 5 chars.
5. Parse `completion_date` and `vpr_valid_until` as datetime.
6. Coerce lat/lon to float.
7. Drop rows outside Syracuse bounding box (lat 42.96–43.12, lon -76.22 to -76.06).
8. Deduplicate on SBL (tax parcel ID), keeping the last occurrence.
9. Derive: `has_vpr`, `vpr_status`, `vpr_tier`, `completion_year`, `completion_month`.

## Testing

19 unit tests covering: column renaming, coordinate dropping, type coercion, geographic filtering, deduplication, VPR status logic, VPR tier mapping, date parsing, metric computation, and chi-square output.

```bash
python -m pytest tests/ -v
```

## Dependencies

All in `requirements.txt`: pandas, numpy, matplotlib, scipy, tabulate, requests.
