"""Testes do Calmar — EXP-0 (dados sintéticos)."""
import sys
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from strategies.metrics import cagr, calmar_ratio


def _result(total_return, equity, max_dd):
    return {"total_return": total_return, "equity": equity,
            "max_drawdown": max_dd}


class TestCagr(unittest.TestCase):
    def test_cagr_one_year(self):
        # +10% em 1 ano (252 intervalos = 253 pontos diários).
        self.assertAlmostEqual(cagr(0.10, 253, 252), 0.10)

    def test_cagr_two_years(self):
        # +21% em 2 anos -> CAGR 10% ao ano.
        self.assertAlmostEqual(cagr(0.21, 505, 252), 0.10)

    def test_cagr_ruin_is_none(self):
        self.assertIsNone(cagr(-1.0, 252, 252))
        self.assertIsNone(cagr(-1.5, 252, 252))

    def test_cagr_invalid_is_none(self):
        self.assertIsNone(cagr(0.10, 0, 252))
        self.assertIsNone(cagr(0.10, 1, 252))
        self.assertIsNone(cagr(0.10, 252, 0))


class TestCalmar(unittest.TestCase):
    def test_calmar_basic(self):
        # CAGR 10% / DD 20% = 0,5 (505 pontos = 504 intervalos = 2 anos).
        res = _result(0.21, [10000.0] * 505, 0.20)
        self.assertAlmostEqual(calmar_ratio(res, 252), 0.50)

    def test_calmar_zero_drawdown_is_none_not_inf(self):
        res = _result(0.10, [10000.0, 11000.0], 0.0)
        self.assertIsNone(calmar_ratio(res, 252))

    def test_calmar_negative_cagr(self):
        res = _result(-0.10, [10000.0, 9000.0], 0.10)
        self.assertLess(calmar_ratio(res, 252), 0.0)

    def test_calmar_no_periods_per_year_is_none(self):
        res = _result(0.10, [10000.0, 11000.0], 0.10)
        self.assertIsNone(calmar_ratio(res, None))


if __name__ == "__main__":
    unittest.main()
