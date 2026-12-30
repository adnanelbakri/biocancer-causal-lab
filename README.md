# BioCancer research demonstration · Synthetic causal-confounding laboratory

**Synthetic data only. Educational demonstration. Not for clinical use.**

A small, dependency-free research demonstration of how an imbalance in a baseline confounder can reverse an observed association, and how direct standardization behaves under a known, deliberately simple data-generating process. It is an independent teaching example associated with the themes of [BioCancer AI](https://www.biocancer.ai/), not a claim about its proprietary platform, an actual study, or a clinical validation.

## Reproduce the experiment

Requires Python 3.10+ and no external packages or data.

```bash
python -m unittest discover -s tests -v
python -m causal_lab --seed 20261230 --replicates 2000 --output results
```

The program generates `results/report.json` (structured details and results) and `results/report.md` (human-readable summary). The seed, version, denominators, probabilities, weights, estimands, and all testable outputs are recorded.

## Design

The following numbers were **chosen for illustration**, not measured:

| Baseline stratum | Unexposed n | Unexposed event probability | Exposed n | Exposed event probability |
|---|---:|---:|---:|---:|
| Low | 800 | 15% | 200 | 10% |
| High | 200 | 35% | 800 | 30% |

The toy contrast is −5 percentage points in each stratum. The constructed count table has 2,000 fictional observations: each stratum contributes half of the target population, but exposure is disproportionately common in the high-event-probability stratum. The pooled observed contrast is therefore **+7 percentage points**, whereas direct standardization to the common stratum distribution gives **−5 percentage points**.

The code then generates repeated synthetic experiments by drawing independent Bernoulli outcomes conditional on exposure and stratum. The exposure and stratum counts are fixed by design. A balanced-allocation scenario (500 exposed and 500 unexposed per stratum) is included as a comparison scenario that removes the designed confounding mechanism. Reported Monte Carlo summaries are bias and RMSE relative to the known synthetic contrast, empirical sampling percentiles, and wrong-sign frequency. The percentiles describe sampling across experiments; they are not clinical confidence intervals.

### Estimand and assumptions

Let A be fictional binary exposure, Y a fictional binary outcome, and L the baseline stratum. The synthetic causal graph is L → A, L → Y, A → Y. The crude association is the event probability in exposed observations minus that in unexposed observations. Direct standardization estimates the difference between the two weighted stratum-specific risks using the same target stratum weights. In the toy model the data-generating probabilities under A=0 and A=1 are known by construction. Identification by standardization in applications requires a defensible causal graph, consistency, conditional exchangeability, positivity, and reliable measurement; these assumptions are not validated by this demo. The program refuses strata with a missing exposure arm. It is not a general estimator for longitudinal treatment, time-to-event outcomes, missing data, unmeasured confounding, or individualized clinical risk.

No patient identifiers, biological measurements, medical treatment, clinical outcomes, or proprietary datasets are used; no AI system is queried. The code is not diagnostic software. No relationship between toy results and patient outcomes is implied.

### Scientific background

Hernán MA, Robins JM. *Causal Inference: What If*. Chapman & Hall/CRC, 2020, updated edition. [Author's book page](https://miguelhernan.org/whatifbook). See the sections on exchangeability, positivity and standardization. The scenario and code in this repository are independently constructed educational examples, not reproduced material from the book.

## Repository layout

- `causal_lab.py`: validated synthetic design, estimators, Monte Carlo experiment, and CLI.
- `tests/test_causal_lab.py`: exact table, balanced comparator, positivity, reproducibility, input validation, and CLI tests.
- `results/report.json`, `results/report.md`: generated reference outputs.
- `.github/workflows/test.yml`: repeatable test runner for GitHub Actions (if enabled).

## License and contributions

This standalone educational module is available under the [MIT License](LICENSE). Contributions are welcome via [CONTRIBUTING.md](CONTRIBUTING.md). The license applies to the material in this repository, not to other BioCancer AI or BioAge projects, their proprietary research, trademarks or datasets.
