"""Build a stakeholder-facing Markdown report from computed metrics and data.

Run:
    python src/build_report.py
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

try:
    from .utils import PROCESSED_DIR, REPORTS_DIR, ensure_directories
except ImportError:
    from utils import PROCESSED_DIR, REPORTS_DIR, ensure_directories


def build_markdown_report() -> Path:
    ensure_directories()
    df = pd.read_csv(PROCESSED_DIR / "vacant_properties_clean.csv",
                     parse_dates=["completion_date"])
    metrics = json.loads((REPORTS_DIR / "summary_metrics.json").read_text())

    # ── Tables ───────────────────────────────────────────────────────────
    zip_table = (
        df.groupby("zip_code").size()
        .sort_values(ascending=False)
        .reset_index(name="vacant_properties")
    )
    zip_md = zip_table.to_markdown(index=False)

    hood_table = (
        df.groupby("neighborhood").size()
        .sort_values(ascending=False)
        .head(15)
        .reset_index(name="vacant_properties")
    )
    hood_md = hood_table.to_markdown(index=False)

    vpr_table = (
        df["vpr_status"].value_counts()
        .reindex(["Unregistered", "Expired", "Valid"])
        .reset_index()
    )
    vpr_table.columns = ["vpr_status", "count"]
    vpr_table["share_pct"] = (vpr_table["count"] / vpr_table["count"].sum() * 100).round(1)
    vpr_md = vpr_table.to_markdown(index=False)

    # Concentration stat
    top3 = zip_table.head(3)
    top3_total = top3["vacant_properties"].sum()
    top3_pct = round(top3_total / len(df) * 100, 1)

    chi = metrics.get("chi_square_test", {})
    sig = "statistically significant" if chi.get("significant_at_05") else "not statistically significant"

    report = f"""\
# Syracuse Vacant Properties — Civic Snapshot Report

## Executive Summary

This report analyses **{metrics['total_properties']:,}** vacant-property records
from the **City of Syracuse Open Data Portal** (Vacant Properties dataset).
These are properties that the city has identified and is monitoring as vacant
structures.

Of these, **{metrics['residential']:,}** ({metrics['residential']/metrics['total_properties']*100:.0f}%)
are residential and **{metrics['commercial']:,}** ({metrics['commercial']/metrics['total_properties']*100:.0f}%)
are commercial. A critical finding is that **{metrics['vpr_unregistered']:,}**
properties ({metrics['vpr_unregistered_pct']}%) have **no Vacant Property
Registration (VPR)** on file — meaning the majority of known vacant properties
in Syracuse are not formally registered with the city's VPR program.

---

## 1. What Is VPR and Why Does It Matter?

Syracuse requires owners of vacant properties to register them through the
**Vacant Property Registration (VPR)** program. Registration involves
submitting a maintenance plan (Plan A, B, or C) and paying an annual fee.
The program is designed to ensure vacant structures are maintained, secured,
and do not become safety hazards or sources of neighbourhood blight.

A property's VPR status falls into three categories:

{vpr_md}

The high proportion of unregistered properties suggests either widespread
non-compliance with the VPR ordinance or a lag between when the city
identifies a vacancy and when enforcement begins.

---

## 2. Where Are Vacant Properties Concentrated?

### By ZIP Code

{zip_md}

The top three ZIP codes (**{', '.join(top3['zip_code'].astype(str))}**) together
account for **{top3_total:,}** of **{metrics['total_properties']:,}** vacant
properties (**{top3_pct}%**). This concentration means targeted enforcement
and intervention in just three postal zones would reach the majority of the
city's vacancy problem.

### By Neighbourhood (Top 15)

{hood_md}

**{metrics['neighborhood_most_vacant']}** leads with {metrics['neighborhood_most_vacant_count']:,}
vacant properties. The list is dominated by neighbourhoods historically
associated with disinvestment on the south, west, and north sides of the city.

---

## 3. Is Vacancy Distribution Random or Patterned?

A chi-square test of independence between neighbourhood and VPR status
yielded χ² = {chi.get('chi2', 'N/A')} (df = {chi.get('degrees_of_freedom', 'N/A')},
p = {chi.get('p_value', 'N/A')}). This result is **{sig}** at α = 0.05,
{
    'meaning VPR compliance rates vary meaningfully across neighbourhoods — some areas have significantly higher non-compliance than others'
    if chi.get('significant_at_05')
    else 'meaning VPR compliance rates are roughly similar across neighbourhoods in this dataset'
}.

---

## 4. VPR Registration Tiers

Among the {metrics['has_vpr_total']:,} properties that *do* have a VPR on file, most
are in their first year of registration. As properties move into Year 2, 3,
and 4+, the count drops sharply — suggesting either that the program is
relatively new for most properties, or that many registrations lapse after
the first year. The presence of "Terminated" registrations indicates some
owners abandon the program entirely.

---

## 5. Temporal Patterns

The VPR completion timeline (see `outputs/figures/vpr_completions_timeline.png`)
shows the monthly pace of VPR certifications being issued. Stakeholders should
watch for sustained drops in certification activity, which may signal declining
enforcement capacity or owner engagement.

---

## 6. Recommendations

1. **Prioritise VPR enforcement in high-vacancy ZIPs.**
   {', '.join(top3['zip_code'].astype(str))} hold {top3_pct}% of all vacant
   properties. Focusing code-enforcement outreach here would maximise impact
   per dollar spent.

2. **Investigate the VPR compliance gap.** With {metrics['vpr_unregistered_pct']}%
   of properties unregistered, the city should audit whether these owners have
   received notices, whether fines are being levied, and whether the VPR
   fee structure is a barrier to compliance.

3. **Track VPR renewal rates.** The steep drop from Year 1 to Year 2
   registrations suggests owners may not be renewing. Automated renewal
   reminders or graduated fee structures could improve retention.

4. **Layer additional datasets.** Linking vacancy records to code-violation
   history, fire-incident reports, and demolition permits would enable a
   predictive risk model — identifying which vacant properties are most
   likely to deteriorate into safety hazards.

---

## 7. Limitations

- This dataset represents the city's current snapshot of *known* vacant
  properties. Actual vacancy may be higher if some properties have not been
  identified or reported.
- The absence of a VPR record may not always indicate non-compliance — some
  properties may be newly identified and not yet in the enforcement pipeline.
- The chi-square test assumes independent observations; spatially clustered
  properties on adjacent parcels may partially violate this assumption.

---

## 8. Data Source and Deliverables

**Source:** City of Syracuse Open Data Portal — Vacant Properties
(`data.syr.gov`, dataset ID `c23882a4f7904747ab7a4cab637d912d_0`)

| Artefact | Location |
|---|---|
| Cleaned dataset | `data/processed/vacant_properties_clean.csv` |
| Summary metrics | `outputs/reports/summary_metrics.json` |
| Charts (10) | `outputs/figures/` |
| This report | `outputs/reports/project_summary.md` |
| Methodology | `METHODOLOGY.md` |
| Data dictionary | `DATA_DICTIONARY.md` |
| Technical docs | `TECHNICAL.md` |

---

*Report generated automatically by `src/build_report.py` from City of Syracuse
Open Data.*
"""
    output_path = REPORTS_DIR / "project_summary.md"
    output_path.write_text(report, encoding="utf-8")
    return output_path


if __name__ == "__main__":
    path = build_markdown_report()
    print(f"  ✓ Report saved → {path}")
