# Contributing to BioCancer Causal Lab

Thank you for helping improve this independent, synthetic research demonstration.

## Scope

This repository is for educational examples in causal inference, transparent simulation and reproducible research. It is not a clinical tool, a real patient cohort, or the proprietary BioCancer AI platform.

Please:
- Use only artificial examples or clearly documented, appropriately licensed public educational material. Do not submit patient records, identifiers, private datasets, API credentials, confidential information or proprietary algorithms.
- Clearly label simulated results and distinguish them from observed evidence. State the estimand, design assumptions, limitations, and what the tests actually establish.
- Submit only material you are authorized to contribute. When the repository's MIT license is adopted, contributions intended for inclusion must be compatible with it; do not add third-party content with incompatible terms.
- Keep the package dependency-free unless there is a specific scientific or technical reason to change that design.

## Workflow

1. Open a GitHub issue describing the problem or proposed feature, its scientific purpose, and a small acceptance criterion.
2. Fork the repository, work on a focused branch, and open a pull request explaining the change, limitations and results.
3. Add or update tests, including a failure or edge case when appropriate.
4. Run the existing tests and reproduce the reference reports locally:

```bash
python -m unittest discover -s tests -v
python -m causal_lab --seed 20261230 --replicates 2000 --output results
```

If a change intentionally changes the reference output, explain the difference and include the updated files. The maintainers will review code and scientific claims and verify GitHub Actions before accepting a contribution. Do not assume a proposed change will be merged.

## Suggested first contributions

- Add tests for additional strata, rare binary outcomes, and reproducible input errors.
- Improve visual or tabular explanations of the fixed-design Monte Carlo results; keep labels synthetic and distinguish sampling percentiles from confidence intervals.
- Add a small, independent synthetic scenario demonstrating sensitivity to an unmeasured confounder, with a stated causal graph, assumptions and explicit limitations.
- Improve accessibility and the documentation of the assumptions and computational reproducibility.

## Conduct and safety

Be respectful, constructive and evidence-oriented. Never request or post personal health information. Report possible security problems privately to GitHub's repository owner through an appropriate secure channel; avoid posting exploit details or credentials in a public issue.

Contributions are subject to maintainer review. No clinical deployment or endorsement is implied. Biocancer AI trademarks, other projects and proprietary R&D are outside the scope of this repository.
