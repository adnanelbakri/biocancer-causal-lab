# Synthetic causal-confounding laboratory — results

**SYNTHETIC DATA ONLY — EDUCATIONAL DEMONSTRATION — NOT FOR CLINICAL USE**

Version 0.1.0 · seed 20261230 · 2,000 repetitions per scenario.

All quantities below are percentage points unless stated otherwise.
The exact table uses constructed event counts; Monte Carlo outcomes are simulated separately.

| Scenario | Known toy contrast | Exact crude | Exact standardized | MC crude bias | MC standardized bias | Crude wrong-sign (%) | Standardized wrong-sign (%) |
|---|---:|---:|---:|---:|---:|---:|---:|
| confounded | -5.00 | 7.00 | -5.00 | 12.00 | -0.01 | 100.00 | 1.65 |
| balanced | -5.00 | -5.00 | -5.00 | 0.02 | 0.02 | 0.25 | 0.30 |

## Interpretation

Changing baseline-stratum composition can reverse the pooled association.
The balanced allocation is a comparison scenario that removes the designed confounding mechanism.
Standardization recovers the known marginal contrast in expectation in this deliberately simple model.
This is not evidence that adjustment works in a real clinical cohort, and the reported sampling quantiles are not clinical confidence intervals.

No real people, drugs, biomarkers, or clinical endpoints are represented.
