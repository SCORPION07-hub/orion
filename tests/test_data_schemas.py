"""Testes de padronização (Etapa 2)."""
import sys
import unittest
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from data.schemas import COLUMNS, standardize


class TestSchemas(unittest.TestCase):
    def test_standardize_sorts_and_dedupes(self):
        df = pd.DataFrame({
            "timestamp": [1700003600, 1700000000, 1700000000],
            "open": [100.0, 99.0, 99.0],
            "high": [101.0, 100.0, 100.0],
            "low": [99.0, 98.0, 98.0],
            "close": [100.5, 99.5, 99.5],
            "volume": [10.0, 5.0, 5.0],
        })
        out = standardize(df, "btc", "coinbase")
        self.assertListEqual(list(out.columns), COLUMNS)
        self.assertEqual(len(out), 2)
        self.assertTrue(out["timestamp"].is_monotonic_increasing)
        self.assertTrue(str(out["timestamp"].dtype).startswith("datetime64"))
        self.assertEqual(out["symbol"].iloc[0], "BTC")
        self.assertEqual(out["source"].iloc[0], "coinbase")

    def test_standardize_drops_nan_close(self):
        df = pd.DataFrame({
            "timestamp": [1700000000, 1700003600],
            "open": [1.0, 1.0], "high": [1.0, 1.0], "low": [1.0, 1.0],
            "close": [None, 2.0], "volume": [1.0, 1.0],
        })
        out = standardize(df, "PETR4.SA", "yahoo")
        self.assertEqual(len(out), 1)

    def test_standardize_sem_timestamp(self):
        df = pd.DataFrame({"close": [1.0]})
        with self.assertRaises(ValueError):
            standardize(df, "BTC", "coinbase")

    def test_standardize_simbolo_maiusculo_e_fonte_registrada(self):
        df = pd.DataFrame({
            "timestamp": [1700000000],
            "open": [1.0], "high": [1.0], "low": [1.0],
            "close": [1.0], "volume": [1.0],
        })
        out = standardize(df, "petr4.sa", "brapi")
        self.assertEqual(out["symbol"].iloc[0], "PETR4.SA")
        self.assertEqual(out["source"].iloc[0], "brapi")
        self.assertEqual(out["close"].iloc[0], 1.0)

    def test_standardize_coage_close_nao_numerico(self):
        df = pd.DataFrame({
            "timestamp": [1700000000, 1700003600],
            "open": [1.0, 1.0], "high": [1.0, 1.0], "low": [1.0, 1.0],
            "close": ["invalido", 2.0], "volume": [1.0, 1.0],
        })
        out = standardize(df, "BTC", "coinbase")
        self.assertEqual(len(out), 1)
        self.assertEqual(out["close"].iloc[0], 2.0)


if __name__ == "__main__":
    unittest.main()
