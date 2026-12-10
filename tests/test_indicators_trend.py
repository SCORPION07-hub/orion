"""Testes de EMA e MACD (Etapa 3)."""
import sys
import unittest
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from indicators.trend import adx, ema, ema9, ema21, macd


class TestTrend(unittest.TestCase):
    def test_ema_constant_series(self):
        s = pd.Series([100.0] * 30)
        out = ema(s, 9)
        self.assertTrue((out.iloc[5:] == 100.0).all())

    def test_ema9_faster_than_ema21_on_rise(self):
        s = pd.Series([float(i) for i in range(1, 51)])
        self.assertGreater(ema9(s).iloc[-1], ema21(s).iloc[-1])

    def test_ema9_equals_ema21_on_flat_after_warmup(self):
        s = pd.Series([50.0] * 40)
        self.assertAlmostEqual(ema9(s).iloc[-1], ema21(s).iloc[-1], places=6)

    def test_macd_rising_series_positive(self):
        s = pd.Series([float(i) for i in range(1, 61)])
        out = macd(s)
        self.assertIn("macd", out.columns)
        self.assertIn("macd_signal", out.columns)
        self.assertIn("macd_hist", out.columns)
        self.assertGreater(out["macd"].iloc[-1], 0)

    def test_macd_flat_series_near_zero(self):
        s = pd.Series([100.0] * 60)
        out = macd(s)
        self.assertAlmostEqual(out["macd"].iloc[-1], 0.0, places=6)


class TestAdx(unittest.TestCase):
    def _ohlc(self, closes):
        closes = pd.Series([float(c) for c in closes])
        return closes * 1.005, closes * 0.995, closes

    def test_columns_and_length(self):
        high, low, close = self._ohlc([100.0 + i for i in range(60)])
        out = adx(high, low, close)
        self.assertEqual(list(out.columns), ["adx", "plus_di", "minus_di"])
        self.assertEqual(len(out), 60)
        self.assertTrue(out["adx"].isna().iloc[:20].all())
        self.assertFalse(out["adx"].isna().iloc[-1])

    def test_strong_uptrend_high_adx_plus_di_above_minus(self):
        high, low, close = self._ohlc(
            [100.0 * (1.01 ** i) for i in range(100)])
        out = adx(high, low, close)
        self.assertGreater(out["adx"].iloc[-1], 25)
        self.assertGreater(out["plus_di"].iloc[-1],
                           out["minus_di"].iloc[-1])

    def test_sideways_low_adx(self):
        import math
        closes = [100.0 + 0.1 * math.sin(i) for i in range(100)]
        high, low, close = self._ohlc(closes)
        out = adx(high, low, close)
        self.assertLess(out["adx"].iloc[-1], 25)

    def test_values_in_range(self):
        high, low, close = self._ohlc(
            [100.0 * (1.01 ** i) for i in range(100)])
        out = adx(high, low, close)
        valid = out.dropna()
        self.assertTrue(((valid >= 0) & (valid <= 100)).all().all())


if __name__ == "__main__":
    unittest.main()
