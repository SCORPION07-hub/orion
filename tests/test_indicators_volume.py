"""Testes de indicadores de volume (Etapa 3)."""
import sys
import unittest
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from indicators.volume import obv, volume_ratio, volume_sma, vwap


class TestVolume(unittest.TestCase):
    def test_volume_sma(self):
        v = pd.Series([10.0, 20.0, 30.0, 40.0])
        out = volume_sma(v, 2)
        self.assertAlmostEqual(out.iloc[-1], 35.0)

    def test_volume_ratio(self):
        v = pd.Series([100.0] * 20 + [200.0])
        out = volume_ratio(v, 20)
        self.assertAlmostEqual(out.iloc[-1], 200.0 / 105.0, places=6)

    def test_obv_manual(self):
        close = pd.Series([10.0, 11.0, 10.0, 11.0])
        vol = pd.Series([100.0, 100.0, 100.0, 100.0])
        out = obv(close, vol)
        # 0, +100, -100 -> 0, +100 -> 100
        self.assertEqual(list(out), [0.0, 100.0, 0.0, 100.0])

    def test_obv_zero_volume_unchanged(self):
        close = pd.Series([10.0, 11.0, 12.0])
        vol = pd.Series([100.0, 0.0, 100.0])
        out = obv(close, vol)
        # Linha 0: 0; linha 1 (vol 0): continua 0; linha 2: +100 -> 100.
        self.assertEqual(list(out), [0.0, 0.0, 100.0])
        self.assertEqual(out.iloc[-1], 100.0)

    def test_vwap_flat_price(self):
        df = pd.DataFrame({
            "high": [10.0, 10.0], "low": [10.0, 10.0],
            "close": [10.0, 10.0], "volume": [100.0, 100.0],
        })
        out = vwap(df)
        self.assertAlmostEqual(float(out.iloc[-1]), 10.0)


if __name__ == "__main__":
    unittest.main()
