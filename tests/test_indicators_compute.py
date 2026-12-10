"""Testes de compute_all (Etapa 3)."""
import sys
import unittest
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from indicators.compute import INDICATOR_COLUMNS, compute_all


def _df(n=50):
    ts = pd.date_range("2026-11-01", periods=n, freq="1h", tz="UTC")
    return pd.DataFrame({
        "timestamp": ts, "symbol": ["BTC"] * n,
        "open": [100.0 + i for i in range(n)],
        "high": [101.0 + i for i in range(n)],
        "low": [99.0 + i for i in range(n)],
        "close": [100.5 + i for i in range(n)],
        "volume": [100.0 + i for i in range(n)],
        "source": ["coinbase"] * n,
    })


class TestComputeAll(unittest.TestCase):
    def test_adds_all_indicators_preserves_origin(self):
        out = compute_all(_df())
        for col in INDICATOR_COLUMNS:
            self.assertIn(col, out.columns)
        self.assertEqual(out["symbol"].iloc[0], "BTC")
        self.assertEqual(out["source"].iloc[0], "coinbase")
        self.assertTrue(out["timestamp"].is_monotonic_increasing)
        self.assertEqual(out.attrs["source"], "coinbase")
        self.assertEqual(out.attrs["symbol"], "BTC")

    def test_no_signal_columns(self):
        out = compute_all(_df())
        for forbidden in ["signal", "buy", "sell", "buy_signal", "sell_signal"]:
            self.assertNotIn(forbidden, out.columns)

    def test_raises_on_insufficient(self):
        with self.assertRaises(ValueError):
            compute_all(_df(n=10))

    def test_volume_zero_flag(self):
        df = _df()
        df.loc[0, "volume"] = 0.0
        out = compute_all(df)
        self.assertTrue(out["volume_zero"].iloc[0])
        self.assertTrue(any("volume_zero" in w for w in out.attrs["warnings"]))


if __name__ == "__main__":
    unittest.main()
