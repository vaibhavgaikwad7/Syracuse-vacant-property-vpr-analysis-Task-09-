# Syracuse Vacant Properties — Civic Snapshot Report

## Executive Summary

This report analyses **1,435** vacant-property records
from the **City of Syracuse Open Data Portal** (Vacant Properties dataset).
These are properties that the city has identified and is monitoring as vacant
structures.

Of these, **1,264** (88%)
are residential and **171** (12%)
are commercial. A critical finding is that **1,002**
properties (69.8%) have **no Vacant Property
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

| vpr_status   |   count |   share_pct |
|:-------------|--------:|------------:|
| Unregistered |    1002 |        69.8 |
| Expired      |     232 |        16.2 |
| Valid        |     201 |        14   |

The high proportion of unregistered properties suggests either widespread
non-compliance with the VPR ordinance or a lag between when the city
identifies a vacancy and when enforcement begins.

---

## 2. Where Are Vacant Properties Concentrated?

### By ZIP Code

|   zip_code |   vacant_properties |
|-----------:|--------------------:|
|      13205 |                 469 |
|      13204 |                 289 |
|      13208 |                 188 |
|      13203 |                 175 |
|      13207 |                  90 |
|      13210 |                  80 |
|      13206 |                  66 |
|      13224 |                  52 |
|      13202 |                  18 |
|      13214 |                   6 |
|      13215 |                   2 |

The top three ZIP codes (**13205, 13204, 13208**) together
account for **946** of **1,435** vacant
properties (**65.9%**). This concentration means targeted enforcement
and intervention in just three postal zones would reach the majority of the
city's vacancy problem.

### By Neighbourhood (Top 15)

| neighborhood      |   vacant_properties |
|:------------------|--------------------:|
| Brighton          |                 207 |
| Northside         |                 149 |
| Near Westside     |                  98 |
| Southside         |                  94 |
| Elmwood           |                  81 |
| Southwest         |                  70 |
| Eastwood          |                  66 |
| North Valley      |                  60 |
| Park Ave          |                  59 |
| Lincoln Hill      |                  58 |
| Washington Square |                  50 |
| Strathmore        |                  47 |
| Salt Springs      |                  47 |
| Court-Woodlawn    |                  39 |
| Far Westside      |                  34 |

**Brighton** leads with 207
vacant properties. The list is dominated by neighbourhoods historically
associated with disinvestment on the south, west, and north sides of the city.

---

## 3. Is Vacancy Distribution Random or Patterned?

A chi-square test of independence between neighbourhood and VPR status
yielded χ² = 104.039 (df = 64,
p = 0.001156). This result is **statistically significant** at α = 0.05,
meaning VPR compliance rates vary meaningfully across neighbourhoods — some areas have significantly higher non-compliance than others.

---

## 4. VPR Registration Tiers

Among the 433 properties that *do* have a VPR on file, most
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
   13205, 13204, 13208 hold 65.9% of all vacant
   properties. Focusing code-enforcement outreach here would maximise impact
   per dollar spent.

2. **Investigate the VPR compliance gap.** With 69.8%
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
