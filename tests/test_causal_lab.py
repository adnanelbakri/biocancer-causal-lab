import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from causal_lab import (
    Cell, DesignCell, WARNING, design, estimate, expected_table, percentile,
    run_experiments, true_contrast,
)


class CausalLabTests(unittest.TestCase):
    def test_exact_simpson_reversal(self):
        r = estimate(expected_table(design()))
        self.assertEqual(r["n"], 2000)
        self.assertAlmostEqual(r["crude_risk_difference"], 0.07)
        self.assertAlmostEqual(r["standardized_risk_difference"], -0.05)
        for value in r["stratum_risk_differences"].values():
            self.assertAlmostEqual(value, -0.05)

    def test_exact_balanced_control(self):
        r = estimate(expected_table(design(False)))
        self.assertAlmostEqual(r["crude_risk_difference"], -0.05)
        self.assertAlmostEqual(r["standardized_risk_difference"], -0.05)

    def test_true_effect(self):
        self.assertAlmostEqual(true_contrast(design()), -0.05)
        self.assertAlmostEqual(true_contrast(design(False)), -0.05)

    def test_target_weights(self):
        r = estimate((Cell("L", 0, 10, 0), Cell("L", 1, 10, 0),
                      Cell("H", 0, 30, 30), Cell("H", 1, 50, 50)))
        self.assertEqual(r["target_stratum_weights"], {"H": 0.8, "L": 0.2})
        self.assertAlmostEqual(r["standardized_risk_difference"], 0)
        self.assertGreater(r["crude_risk_difference"], 0)

    def test_positivity_failure(self):
        with self.assertRaisesRegex(ValueError, "positivity"):
            estimate([Cell("L", 0, 2, 1), Cell("H", 1, 2, 1)])

    def test_duplicate_cell(self):
        with self.assertRaisesRegex(ValueError, "duplicate"):
            estimate([Cell("L", 0, 2, 1), Cell("L", 0, 4, 1)])

    def test_invalid_inputs(self):
        for args in [("L", 1, 0, 0), ("L", 0, 2, 3), ("L", 2, 2, 1),
                     ("", 1, 4, 2), ("L", 0, 2.5, 1)]:
            with self.subTest(args=args):
                with self.assertRaises(ValueError):
                    Cell(*args)
        with self.assertRaises(ValueError):
            DesignCell("L", 0, 2, float("nan"))
        with self.assertRaises(ValueError):
            run_experiments(0)

    def test_percentile_interpolation(self):
        self.assertAlmostEqual(percentile([0, 10], 0.25), 2.5)

    def test_reproducibility(self):
        a = run_experiments(20, 42)
        self.assertEqual(a, run_experiments(20, 42))
        self.assertNotEqual(a, run_experiments(20, 43))
        self.assertEqual(a["warning"], WARNING)

    def test_monte_carlo_bias_pattern(self):
        r = run_experiments(500, 20261230)["scenarios"]
        self.assertGreater(r["confounded"]["crude"]["bias_vs_known_truth"], 0.10)
        self.assertLess(abs(r["confounded"]["standardized"]["bias_vs_known_truth"]), 0.004)
        self.assertLess(abs(r["balanced"]["crude"]["bias_vs_known_truth"]), 0.004)
        self.assertGreater(r["confounded"]["crude"]["wrong_sign_fraction"], 0.95)
        self.assertLess(r["confounded"]["standardized"]["wrong_sign_fraction"], 0.10)

    def test_cli_writes_both_formats(self):
        with tempfile.TemporaryDirectory() as td:
            out = Path(td)
            r = subprocess.run(
                [sys.executable, "-m", "causal_lab", "--replicates", "10",
                 "--seed", "5", "--output", str(out)],
                capture_output=True, text=True, check=True,
            )
            self.assertIn(WARNING, r.stdout)
            self.assertEqual(json.loads((out / "report.json").read_text())["seed"], 5)
            self.assertIn(WARNING, (out / "report.md").read_text())


if __name__ == "__main__":
    unittest.main()
