"""Testes de RSI 14 (Etapa 3)."""
import sys
import unittest
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from indicators.momentum import rsi14


class TestRSI(unittest.TestCase):
    def test_rsi_all_up_is_100(self):
        s = pd.Series([float(i) for i in range(1, 51)])
        self.assertAlmostEqual(rsi14(s).iloc[-1], 100.0, places=6)

    def test_rsi_all_down_is_0(self):
        s = pd.Series([float(50 - i) for i in range(50)])
        self.assertAlmostEqual(rsi14(s).iloc[-1], 0.0, places=6)

    def test_rsi_flat_is_50(self):
        s = pd.Series([100.0] * 50)
        self.assertAlmostEqual(rsi14(s).iloc[-1], 50.0, places=6)

    def test_rsi_range_0_100(self):
        s = pd.Series([100, 102, 101, 105, 103, 107, 106, 110, 108, 112,
                       111, 115, 113, 117, 116, 120, 118, 122, 121, 125,
                       123, 127, 126, 130, 128, 132, 131, 135, 133, 137,
                       136, 140, 138, 142, 141, 145, 143, 147, 146, 150,
                       148, 152, 151, 155, 153, 157, 156, 160, 158, 162], dtype=float)
        out = rsi14(s).dropna()
        self.assertTrue(((out >= 0) & (out <= 100)).all())

    def test_rsi_first_values_nan(self):
        s = pd.Series([float(i) for i in range(1, 51)])
        out = rsi14(s)
        self.assertTrue(out.iloc[:13].isna().all())


if __name__ == "__main__":
    unittest.main()
