# Project Proposal: Syracuse Vacant Property VPR Compliance Analysis

## Project Title and Summary

**Vacant Property Registration (VPR) Compliance Analysis for Syracuse Neighbourhoods.** This project uses the City of Syracuse Vacant Properties dataset to analyse the geographic distribution of vacancy across the city and assess compliance with the municipal Vacant Property Registration program. The deliverable is a reproducible data pipeline that produces 10 visualisations, statistical tests, and a stakeholder-facing narrative report identifying where the city should focus enforcement and redevelopment resources.

## Problem Statement

Syracuse requires owners of vacant properties to register through the Vacant Property Registration (VPR) program, which mandates maintenance plans and annual fees to prevent vacant structures from becoming safety hazards or sources of neighbourhood blight. However, the city currently lacks a clear, data-driven picture of how many vacant properties are actually registered, where non-compliance is concentrated, and whether enforcement patterns differ across neighbourhoods.

This analysis answers three questions that city officials, neighbourhood associations, and housing advocates are asking: (1) What share of known vacant properties are VPR-compliant? (2) Which ZIP codes and neighbourhoods carry a disproportionate share of the vacancy burden? (3) Do VPR compliance rates vary significantly across neighbourhoods, or is non-compliance roughly uniform? Answering these questions helps the city target code-enforcement resources, evaluate the effectiveness of the VPR program, and communicate vacancy patterns to residents.

## Data Sources

- **Primary:** City of Syracuse Open Data Portal -- Vacant Properties dataset (dataset ID `c23882a4f7904747ab7a4cab637d912d_0`). 1,441 records with SBL (parcel ID), address, ZIP, owner, property type, neighbourhood, VPR registration result, VPR plan type, completion date, validity status, and lat/lon coordinates. Updated periodically by the city. Quality is generally good; 6 records lack valid coordinates and 23 lack neighbourhood labels.
- **Potential enrichment (future work):** Code violation history, fire incident reports, demolition permits, Census demographic data by tract.

## Technical Approach

The project follows a reproducible pipeline architecture: raw CSV from the portal is cleaned and enriched by `process_data.py` (column standardisation, geographic validation, VPR status derivation), then analysed by `analyze_data.py` (descriptive metrics, 10 charts, chi-square test of independence), and summarised by `build_report.py` (stakeholder Markdown narrative with tables and recommendations).

LLM augmentation (Claude, Anthropic) is used for hypothesis generation during exploratory analysis, narrative drafting for the stakeholder report, and code generation for the pipeline. All LLM-generated claims are validated against deterministic computations from the data. Bias checks follow Task 8 techniques: prompts are reviewed for leading framing, and alternative framings are tested to ensure conclusions are robust.

## Deliverable Description

The deliverable is a fully structured GitHub repository containing: the raw portal CSV, a reproducible cleaning and analysis pipeline (Python), 10 publication-quality visualisations, a summary metrics JSON, a stakeholder-facing Markdown report with executive summary, tabular breakdowns, narrative interpretation, and actionable recommendations, an EDA notebook with observations, 19 unit tests, and full documentation (README, TECHNICAL, METHODOLOGY, DATA_DICTIONARY).

## Success Criteria

- Pipeline runs end-to-end from raw data to all outputs without manual intervention
- At least 3 non-obvious findings emerge from the analysis
- Chi-square test produces a statistically valid result on neighbourhood vs. VPR status
- Stakeholder report is understandable by a non-technical city council member
- All 19 unit tests pass
- Documentation is sufficient for a developer to reproduce the project without additional guidance

## Timeline

| Week | Activity |
|---|---|
| 1-2 | Portal exploration, dataset selection, proposal writing |
| 3-4 | Data acquisition, quality assessment, EDA notebook |
| 5-7 | Pipeline development (cleaning, analysis, charting) |
| 8-9 | Stakeholder report, chi-square testing, spatial analysis |
| 10 | Unit tests, edge-case handling, LLM validation documentation |
| 11-12 | Documentation polish, README, presentation prep |
| 13 | Final submission and presentation |

## Risks and Mitigations

- **Data staleness:** The portal dataset may not reflect the most current vacancy status. *Mitigation:* `fetch_data.py` supports live refresh; all findings are dated.
- **Missing VPR records ≠ non-compliance:** Some properties may be newly identified and not yet in the enforcement pipeline. *Mitigation:* Explicitly noted in the report limitations section.
- **Small cell sizes in chi-square:** Some neighbourhood × status combinations may have very few observations. *Mitigation:* Chi-square is run on the full contingency table; interpretation notes the assumption of independent observations.
- **Scope creep toward predictive modelling:** Tempting but out of scope for a single-semester deliverable. *Mitigation:* Flagged as future work; current scope focuses on descriptive and inferential analysis.
