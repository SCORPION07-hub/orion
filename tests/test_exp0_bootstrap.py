"""Testes do bootstrap em blocos — EXP-0 (só especificação, dados sintéticos).

O bootstrap de estratégias não é executado na EXP-0. Estes testes só
preparam a especificação e o teste técnico com dados sintéticos.
"""
import sys
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from strategies.bootstrap import block_bootstrap_expectancy


def _synthetic(n_months=12, per_month=5):
    """Trades sintéticos: 12 meses, 5 trades por mês, retornos fixos."""
    returns = []
    months = []
    for m in range(n_months):
        for i in range(per_month):
            returns.append(0.01 * (1 if (i + m) % 2 == 0 else -1))
            months.append(f"2025-{m + 1:02d}")
    return returns, months


class TestBlockBootstrap(unittest.TestCase):
    def test_reproducible_with_fixed_seed(self):
        returns, months = _synthetic()
        a = block_bootstrap_expectancy(returns, months, n_resamples=200,
                                       seed=42)
        b = block_bootstrap_expectancy(returns, months, n_resamples=200,
                                       seed=42)
        self.assertEqual(a, b)

    def test_ci_bounds_ordered(self):
        returns, months = _synthetic()
        res = block_bootstrap_expectancy(returns, months, n_resamples=500,
                                         seed=1)
        self.assertLessEqual(res["ci_low"], res["ci_high"])
        self.assertEqual(res["n_months"], 12)
        self.assertEqual(res["n_resamples"], 500)
        self.assertEqual(res["ci"], 0.90)

    def test_observed_expectancy_is_mean(self):
        returns, months = _synthetic()
        res = block_bootstrap_expectancy(returns, months, n_resamples=50,
                                         seed=1)
        expected = sum(returns) / len(returns)
        self.assertAlmostEqual(res["observed_expectancy"], expected)

    def test_positive_returns_ci_above_zero(self):
        returns = [0.02] * 60
        months = [f"2025-{m + 1:02d}" for m in range(12) for _ in range(5)]
        res = block_bootstrap_expectancy(returns, months, n_resamples=200,
                                         seed=3)
        self.assertGreater(res["ci_low"], 0.0)

    def test_invalid_inputs_raise(self):
        with self.assertRaises(ValueError):
            block_bootstrap_expectancy([], [])
        with self.assertRaises(ValueError):
            block_bootstrap_expectancy([0.01], ["2025-01", "2025-02"])
        with self.assertRaises(ValueError):
            block_bootstrap_expectancy([0.01], ["2025-01"], ci=1.0)

    def test_fewer_than_12_months_raises(self):
        # Mínimo de 12 meses completos (Atlas): 1 mês colapsa o IC.
        returns, months = _synthetic(n_months=1)
        with self.assertRaises(ValueError):
            block_bootstrap_expectancy(returns, months, n_resamples=50,
                                       seed=1)
        returns, months = _synthetic(n_months=11)
        with self.assertRaises(ValueError):
            block_bootstrap_expectancy(returns, months, n_resamples=50,
                                       seed=1)

    def test_12_months_runs(self):
        returns, months = _synthetic(n_months=12)
        res = block_bootstrap_expectancy(returns, months, n_resamples=50,
                                         seed=1)
        self.assertEqual(res["n_months"], 12)


if __name__ == "__main__":
    unittest.main()
