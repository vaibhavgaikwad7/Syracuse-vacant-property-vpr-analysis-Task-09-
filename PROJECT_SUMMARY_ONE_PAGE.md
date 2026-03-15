# One-Page Project Summary

## Title
**Vacant Property and VPR Compliance Analysis for Syracuse Neighbourhoods**

## Problem
Syracuse's Vacant Property Registration (VPR) program requires owners of vacant structures to register and maintain them. Understanding where vacant properties concentrate, who owns them, and whether they are VPR-compliant helps the city target enforcement and redevelopment resources.

## Data
City of Syracuse Open Data Portal — **Vacant Properties** dataset. 1,441 records (1,435 after cleaning), covering address, owner, property type, neighbourhood, ZIP code, VPR registration status, plan type, and geographic coordinates.

## What I Built
- A data-cleaning pipeline with geographic validation, deduplication, and derived VPR compliance fields
- 10 visualisations: ZIP and neighbourhood distributions, VPR status breakdown, property type split, registration tier chart, spatial scatter map, non-compliance heatmap, concentration curve, and VPR completion timeline
- A chi-square test confirming that VPR compliance varies significantly by neighbourhood
- A stakeholder-facing narrative report with tables, interpretation, and actionable recommendations
- 19 unit tests and full documentation (README, TECHNICAL, METHODOLOGY, DATA_DICTIONARY)

## Key Findings
1. ~70% of vacant properties have no VPR registration — a major compliance gap.
2. Three ZIP codes hold roughly two-thirds of all vacant properties.
3. Brighton (209), Northside (149), and Near Westside (98) are the top-three neighbourhoods.
4. VPR compliance rates differ significantly across neighbourhoods (chi-square, p < 0.05).
5. Most registrations are Year 1; steep drop-off suggests poor renewal rates.

## Skills Demonstrated
Data acquisition from public portals · data cleaning and validation · exploratory data analysis · statistical testing (chi-square) · data visualisation · reproducible pipeline design · version-controlled project organisation · documentation for technical and stakeholder audiences · LLM-assisted development
