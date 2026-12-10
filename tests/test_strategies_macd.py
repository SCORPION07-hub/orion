"""Testes da estratégia MACD (Etapa 4)."""
import sys
import unittest
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from strategies.base import Signal
from strategies.macd import generate_signals


class TestMACD(unittest.TestCase):
    def test_cross_up_buy(self):
        df = pd.DataFrame({
            "close": [100.0] * 4,
            "macd": [-1.0, -0.5, 0.5, 1.0],
            "macd_signal": [0.0, 0.0, 0.0, 0.0],
        })
        out = generate_signals(df)
        # Linha 2: cruza para cima e macd>0 -> BUY. Linha 0/1: WAIT.
        self.assertEqual(out.iloc[2], Signal.BUY)

    def test_cross_down_sell(self):
        df = pd.DataFrame({
            "close": [100.0] * 4,
            "macd": [1.0, 0.5, -0.5, -1.0],
            "macd_signal": [0.0, 0.0, 0.0, 0.0],
        })
        out = generate_signals(df)
        self.assertEqual(out.iloc[2], Signal.SELL)

    def test_no_cross_wait(self):
        df = pd.DataFrame({
            "close": [100.0] * 4,
            "macd": [1.0, 1.0, 1.0, 1.0],
            "macd_signal": [0.0, 0.0, 0.0, 0.0],
        })
        out = generate_signals(df)
        self.assertTrue((out == Signal.WAIT).all())

    def test_missing_column_raises(self):
        df = pd.DataFrame({"close": [100.0], "macd": [1.0]})
        with self.assertRaises(ValueError):
            generate_signals(df)


if __name__ == "__main__":
    unittest.main()
