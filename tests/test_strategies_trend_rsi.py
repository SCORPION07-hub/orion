"""Testes da estratégia Tendência + RSI (Etapa 4)."""
import sys
import unittest
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from strategies.base import Signal
from strategies.trend_rsi import generate_signals


def _df(n=10, ema9=11.0, ema21=10.0, rsi=50.0, vr=1.0):
    return pd.DataFrame({
        "close": [100.0] * n, "ema9": [ema9] * n, "ema21": [ema21] * n,
        "rsi14": [rsi] * n, "volume_ratio": [vr] * n,
    })


class TestTrendRSI(unittest.TestCase):
    def test_buy_on_uptrend(self):
        out = generate_signals(_df())
        self.assertTrue((out == Signal.BUY).all())

    def test_sell_on_downtrend(self):
        out = generate_signals(_df(ema9=9.0, ema21=10.0))
        self.assertTrue((out == Signal.SELL).all())

    def test_wait_when_rsi_overbought(self):
        out = generate_signals(_df(rsi=80.0))
        self.assertTrue((out == Signal.WAIT).all())

    def test_wait_when_volume_zero(self):
        out = generate_signals(_df(vr=0.0))
        self.assertTrue((out == Signal.WAIT).all())

    def test_wait_on_nan(self):
        df = _df()
        df.loc[0, "rsi14"] = None
        out = generate_signals(df)
        self.assertEqual(out.iloc[0], Signal.WAIT)

    def test_missing_column_raises(self):
        df = _df().drop(columns=["rsi14"])
        with self.assertRaises(ValueError):
            generate_signals(df)


if __name__ == "__main__":
    unittest.main()
