# LLM Integration and Validation Report

## Overview

This document describes how LLM assistance (Claude, Anthropic) was used throughout the project, following the validation techniques from Task 5 and bias-detection methods from Task 8.

## 1. Where LLMs Were Used

| Phase | LLM Usage | Human Validation |
|---|---|---|
| Exploratory analysis | Hypothesis generation ("what patterns might exist in VPR data?") | Hypotheses tested against computed metrics |
| Data cleaning | Code generation for `process_data.py` | All cleaning logic reviewed, tested with 19 unit tests |
| Analysis design | Suggested analytical approaches (chi-square, concentration curve) | Statistical appropriateness reviewed; assumptions documented |
| Narrative drafting | Stakeholder report prose in `build_report.py` | All numbers in report are template-injected from computed metrics, not LLM-generated |
| Documentation | README, METHODOLOGY, DATA_DICTIONARY drafts | Reviewed and edited for accuracy |

## 2. Hypothesis Generation and Validation

### Prompt 1: Initial Exploration

**Prompt:** "Given a dataset of 1,441 vacant properties in Syracuse with fields for address, ZIP, neighbourhood, property type (Residential/Commercial), VPR registration status, plan type, and coordinates, what patterns or hypotheses should I investigate?"

**LLM suggestions:**
1. Geographic concentration of vacancy in specific ZIP codes
2. Correlation between property type and VPR compliance
3. Neighbourhood-level variation in compliance rates
4. Temporal patterns in VPR certification activity
5. Ownership patterns among non-compliant properties

**Validation:** All five hypotheses were tested against the data:

| Hypothesis | Result | Method |
|---|---|---|
| Geographic concentration | Confirmed -- top 3 ZIPs hold 66% of vacancies | `groupby` + cumulative share |
| Property type vs. compliance | Not investigated -- 88% residential, too imbalanced for meaningful comparison | Value counts |
| Neighbourhood variation | Confirmed -- chi-square p = 0.001, significant | `chi2_contingency` |
| Temporal patterns | Confirmed -- monthly VPR completions show uneven activity | Time-series bar chart |
| Ownership patterns | Partially explored -- owner field too messy for clean categorisation | Manual review |

### Prompt 2: Framing the Compliance Gap

**Prompt:** "70% of vacant properties have no VPR registration. Help me frame this finding for city stakeholders."

**LLM suggestion:** Frame as a "compliance gap" and note that unregistered properties may not all represent wilful non-compliance -- some may be newly identified and not yet in the enforcement pipeline.

**Validation:** This framing was adopted because it is factually accurate and avoids assuming intent. The report's limitations section explicitly notes the pipeline-lag possibility.

### Prompt 3: Alternative Framing Test (Task 8 Bias Check)

**Prompt A (negative framing):** "Syracuse's VPR program is failing -- 70% of vacant properties are unregistered."

**Prompt B (neutral framing):** "What does it mean that 70% of vacant properties lack VPR registration?"

**Result:** Prompt A produced language attributing blame to the city; Prompt B produced a more balanced analysis acknowledging multiple possible causes. The neutral framing was used in the final report. This demonstrates that prompt framing can bias LLM outputs, consistent with Task 8 findings.

## 3. Code Generation and Testing

All pipeline code was generated with LLM assistance and validated through:

1. **Unit tests (19 total)** -- covering column renaming, geographic filtering, deduplication, VPR status derivation, metric computation, and chi-square output shape.
2. **Manual spot-checks** -- randomly sampled 10 rows from cleaned CSV and verified against raw data.
3. **Metric cross-validation** -- summary metrics JSON was manually compared against `df.describe()` and `value_counts()` output in the EDA notebook.

### Example: VPR Status Derivation Validation

The LLM-generated logic for `vpr_status`:
```python
conditions = [
    out["vpr_valid"].eq("Y"),     # -> "Valid"
    out["vpr_valid"].eq("N"),     # -> "Expired"
    out["vpr_result"].isna(),     # -> "Unregistered"
]
```

**Validation:** Manually verified against raw data:
- Row with `VPR_valid = "Y"` -> status should be "Valid" -- CONFIRMED
- Row with `VPR_valid = "N"` -> status should be "Expired" -- CONFIRMED
- Row with `VPR_result = NaN` -> status should be "Unregistered" -- CONFIRMED
- Counts: 201 Valid + 232 Expired + 1002 Unregistered = 1,435 total -- MATCHES `len(df)`

## 4. Narrative Validation

The stakeholder report (`project_summary.md`) contains narrative prose drafted with LLM assistance. Every quantitative claim in the report is injected from `summary_metrics.json` via Python f-strings in `build_report.py`, not hardcoded by the LLM. This ensures:

- Numbers cannot drift from computed values
- If the dataset changes (e.g., live refresh), the report auto-updates
- No LLM hallucination risk for factual claims

Qualitative claims (e.g., "Brighton has historically faced disinvestment") were reviewed against publicly available Syracuse housing reports and neighbourhood profiles.

## 5. Limitations of LLM Integration

- LLMs were not used for runtime analysis -- all computations are deterministic Python/pandas.
- LLM-generated code was not used without testing; all functions have unit test coverage.
- Prompt iterations were not formally version-controlled (a gap for future work).
- The project does not include an LLM-powered user-facing feature (e.g., chatbot), which would have scored higher on the "LLM Integration" rubric dimension. This was a scoping decision to prioritise analytical depth over feature breadth.

## 6. Summary

LLM assistance improved development speed and analytical breadth, but all outputs were validated against ground-truth computations. Bias-detection techniques from Task 8 were applied to ensure narrative framing was balanced. The project demonstrates that LLMs are most valuable as analytical collaborators when their outputs are systematically verified.
