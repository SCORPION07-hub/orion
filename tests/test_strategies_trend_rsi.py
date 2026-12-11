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

    def test_sell_blocked_on_zero_volume(self):
        """P-39 (Wave 2b): SELL sobre linha de volume zero vira
        WAIT — antes desta correção o SELL (só EMA) operava sobre
        candles sem volume; o BUY já era barrado pelo vr >= 0,5."""
        out = generate_signals(_df(ema9=9.0, ema21=10.0, vr=0.0))
        self.assertTrue((out == Signal.WAIT).all())

    def test_sell_blocked_on_zero_volume_with_volume_column(self):
        """Com coluna 'volume': a linha de volume 0 vira WAIT
        mesmo com volume_ratio artificialmente válido (1,0) — é a
        coluna de volume que decide, não o ratio."""
        df = _df(n=3, ema9=9.0, ema21=10.0, vr=1.0)
        df["volume"] = [100.0, 0.0, 100.0]
        out = generate_signals(df)
        self.assertEqual(out.iloc[0], Signal.SELL)
        self.assertEqual(out.iloc[1], Signal.WAIT)
        self.assertEqual(out.iloc[2], Signal.SELL)

    def test_buy_blocked_on_zero_volume_with_volume_column(self):
        """Com coluna 'volume': BUY sobre volume 0 vira WAIT
        mesmo com volume_ratio 1,0."""
        df = _df(n=3, vr=1.0)
        df["volume"] = [100.0, 0.0, 100.0]
        out = generate_signals(df)
        self.assertEqual(out.iloc[0], Signal.BUY)
        self.assertEqual(out.iloc[1], Signal.WAIT)
        self.assertEqual(out.iloc[2], Signal.BUY)

    def test_volume_nan_is_wait(self):
        """Volume ausente (NaN) também é sem descoberta de preço:
        WAIT (P-39: volume zero ou ausente)."""
        df = _df(n=3, ema9=9.0, ema21=10.0, vr=1.0)
        df["volume"] = [100.0, float("nan"), 100.0]
        out = generate_signals(df)
        self.assertEqual(out.iloc[0], Signal.SELL)
        self.assertEqual(out.iloc[1], Signal.WAIT)
        self.assertEqual(out.iloc[2], Signal.SELL)

    def test_normal_sell_still_fires(self):
        """Guarda contra bloqueio excessivo: volume válido e
        downtrend continuam gerando SELL."""
        df = _df(ema9=9.0, ema21=10.0, vr=1.0)
        df["volume"] = [100.0] * 10
        out = generate_signals(df)
        self.assertTrue((out == Signal.SELL).all())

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
