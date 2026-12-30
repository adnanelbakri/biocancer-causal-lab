"""Reproducible causal-confounding teaching lab. Synthetic data only."""
from __future__ import annotations

import argparse
import json
import math
import random
import statistics
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable

VERSION = "0.1.0"
WARNING = "SYNTHETIC DATA ONLY — EDUCATIONAL DEMONSTRATION — NOT FOR CLINICAL USE"


@dataclass(frozen=True)
class Cell:
    stratum: str
    exposure: int
    count: int
    events: int

    def __post_init__(self):
        if not isinstance(self.stratum, str) or not self.stratum.strip():
            raise ValueError("stratum must be a non-empty label")
        if type(self.exposure) is not int or self.exposure not in (0, 1):
            raise ValueError("exposure must be binary (0 or 1)")
        if type(self.count) is not int or type(self.events) is not int:
            raise ValueError("counts must be integers")
        if self.count <= 0 or not 0 <= self.events <= self.count:
            raise ValueError("each cell needs positive count and 0 <= events <= count")

    @property
    def risk(self) -> float:
        return self.events / self.count


@dataclass(frozen=True)
class DesignCell:
    stratum: str
    exposure: int
    count: int
    event_probability: float

    def __post_init__(self):
        Cell(self.stratum, self.exposure, self.count, 0)
        if not math.isfinite(self.event_probability) or not 0 <= self.event_probability <= 1:
            raise ValueError("event probability must be finite and in [0,1]")


def design(confounded: bool = True) -> tuple[DesignCell, ...]:
    """Two equal-sized baseline strata, fixed exposure allocation within each."""
    low_exposed, high_exposed = (200, 800) if confounded else (500, 500)
    return (
        DesignCell("low", 0, 1000 - low_exposed, 0.15),
        DesignCell("low", 1, low_exposed, 0.10),
        DesignCell("high", 0, 1000 - high_exposed, 0.35),
        DesignCell("high", 1, high_exposed, 0.30),
    )


def expected_table(cells: Iterable[DesignCell]) -> tuple[Cell, ...]:
    """Illustrative integer counts exactly matching the chosen toy probabilities."""
    return tuple(
        Cell(c.stratum, c.exposure, c.count, round(c.count * c.event_probability))
        for c in cells
    )


def estimate(cells: Iterable[Cell]) -> dict:
    """Crude and empirical-target directly standardized risk differences (1 minus 0)."""
    cells = tuple(cells)
    if not cells:
        raise ValueError("no cells")
    by_key = {(c.stratum, c.exposure): c for c in cells}
    if len(by_key) != len(cells):
        raise ValueError("duplicate stratum/exposure cell")
    strata = sorted({c.stratum for c in cells})
    for s in strata:
        if (s, 0) not in by_key or (s, 1) not in by_key:
            raise ValueError(f"positivity failure: stratum {s!r} lacks an exposure arm")
    n = sum(c.count for c in cells)
    crude = {
        a: sum(c.events for c in cells if c.exposure == a)
        / sum(c.count for c in cells if c.exposure == a)
        for a in (0, 1)
    }
    weights = {
        s: sum(by_key[s, a].count for a in (0, 1)) / n for s in strata
    }
    standardized = {
        a: math.fsum(weights[s] * by_key[s, a].risk for s in strata)
        for a in (0, 1)
    }
    differences = {s: by_key[s, 1].risk - by_key[s, 0].risk for s in strata}
    return {
        "n": n,
        "cells": [asdict(c) | {"risk": c.risk} for c in cells],
        "target_stratum_weights": weights,
        "crude_risk": {str(a): crude[a] for a in (0, 1)},
        "standardized_risk": {str(a): standardized[a] for a in (0, 1)},
        "stratum_risk_differences": differences,
        "crude_risk_difference": crude[1] - crude[0],
        "standardized_risk_difference": standardized[1] - standardized[0],
    }


def true_contrast(cells: Iterable[DesignCell]) -> float:
    """Known synthetic marginal contrast, using the fixed stratum distribution."""
    cells = tuple(cells)
    keys = {(c.stratum, c.exposure): c for c in cells}
    # Reuse input validation; this also checks presence of both arms.
    target = estimate(expected_table(cells))["target_stratum_weights"]
    return math.fsum(
        w * (keys[s, 1].event_probability - keys[s, 0].event_probability)
        for s, w in target.items()
    )


def sample_table(cells: Iterable[DesignCell], rng: random.Random) -> tuple[Cell, ...]:
    """Independent Bernoulli draws; fixed denominators, no real records."""
    return tuple(
        Cell(c.stratum, c.exposure, c.count,
             sum(rng.random() < c.event_probability for _ in range(c.count)))
        for c in cells
    )


def percentile(values: list[float], q: float) -> float:
    """Linear-interpolated empirical quantile, not a confidence interval."""
    if not values or not 0 <= q <= 1:
        raise ValueError("nonempty values and quantile in [0,1] required")
    x = sorted(values)
    i = (len(x) - 1) * q
    a, b = math.floor(i), math.ceil(i)
    return x[a] + (i - a) * (x[b] - x[a])


def summarize(values: list[float], truth: float) -> dict:
    return {
        "mean": statistics.fmean(values),
        "bias_vs_known_truth": statistics.fmean(v - truth for v in values),
        "rmse_vs_known_truth": math.sqrt(statistics.fmean((v - truth) ** 2 for v in values)),
        "empirical_sampling_percentiles_2_5_97_5": [percentile(values, 0.025), percentile(values, 0.975)],
        "wrong_sign_fraction": statistics.fmean((v * truth) < 0 for v in values) if truth else None,
    }


def run_experiments(replicates: int = 2000, seed: int = 20261230) -> dict:
    if type(replicates) is not int or not 1 <= replicates <= 100_000:
        raise ValueError("replicates must be an integer from 1 to 100000")
    if type(seed) is not int:
        raise ValueError("seed must be an integer")
    scenarios = {}
    for label, confounded in (("confounded", True), ("balanced", False)):
        cells = design(confounded)
        truth = true_contrast(cells)
        rng = random.Random(seed)
        crude_values, adjusted_values = [], []
        for _ in range(replicates):
            est = estimate(sample_table(cells, rng))
            crude_values.append(est["crude_risk_difference"])
            adjusted_values.append(est["standardized_risk_difference"])
        scenarios[label] = {
            "design": [asdict(c) for c in cells],
            "known_synthetic_risk_difference": truth,
            "exact_expected_count_example": estimate(expected_table(cells)),
            "crude": summarize(crude_values, truth),
            "standardized": summarize(adjusted_values, truth),
            "estimate_sign_reversal_fraction": statistics.fmean(
                (c * a) < 0 for c, a in zip(crude_values, adjusted_values)
            ),
        }
    return {
        "version": VERSION,
        "warning": WARNING,
        "seed": seed,
        "replicates_per_scenario": replicates,
        "units": "risk differences as proportions; multiply by 100 for percentage points",
        "model": "Independent Bernoulli outcomes; exposure allocation and stratum counts fixed",
        "scenarios": scenarios,
    }


def report_markdown(report: dict) -> str:
    lines = [
        "# Synthetic causal-confounding laboratory — results",
        "",
        f"**{report['warning']}**",
        "",
        f"Version {report['version']} · seed {report['seed']} · "
        f"{report['replicates_per_scenario']:,} repetitions per scenario.",
        "",
        "All quantities below are percentage points unless stated otherwise.",
        "The exact table uses constructed event counts; Monte Carlo outcomes are simulated separately.",
        "",
        "| Scenario | Known toy contrast | Exact crude | Exact standardized | MC crude bias | MC standardized bias | Crude wrong-sign (%) | Standardized wrong-sign (%) |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for name, s in report["scenarios"].items():
        e = s["exact_expected_count_example"]
        vals = [s["known_synthetic_risk_difference"], e["crude_risk_difference"],
                e["standardized_risk_difference"], s["crude"]["bias_vs_known_truth"],
                s["standardized"]["bias_vs_known_truth"],
                s["crude"]["wrong_sign_fraction"], s["standardized"]["wrong_sign_fraction"]]
        lines.append("| " + name + " | " + " | ".join(f"{100*v:.2f}" for v in vals) + " |")
    lines += ["", "## Interpretation", "",
              "Changing baseline-stratum composition can reverse the pooled association.",
              "The balanced allocation is a comparison scenario that removes the designed confounding mechanism.",
              "Standardization recovers the known marginal contrast in expectation in this deliberately simple model.",
              "This is not evidence that adjustment works in a real clinical cohort, and the reported sampling quantiles are not clinical confidence intervals.",
              "", "No real people, drugs, biomarkers, or clinical endpoints are represented.", ""]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=20261230)
    parser.add_argument("--replicates", type=int, default=2000)
    parser.add_argument("--output", type=Path, default=Path("results"))
    args = parser.parse_args(argv)
    try:
        report = run_experiments(args.replicates, args.seed)
    except ValueError as exc:
        parser.error(str(exc))
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / "report.json").write_text(json.dumps(report, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    (args.output / "report.md").write_text(report_markdown(report), encoding="utf-8")
    print(report_markdown(report))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
