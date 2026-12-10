"""Testes de armazenamento local (Etapa 2)."""
import sys
import tempfile
import unittest
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

import data.storage as storage_mod
from data import storage


class TestStorage(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.orig = storage_mod.RAW_DIR
        storage_mod.RAW_DIR = Path(self.tmp.name)
        self.df = pd.DataFrame({
            "timestamp": pd.to_datetime(["2026-12-06T10:00:00Z"]),
            "symbol": ["BTC"], "open": [1.0], "high": [1.0], "low": [1.0],
            "close": [2.0], "volume": [3.0], "source": ["coinbase"],
        })

    def tearDown(self):
        storage_mod.RAW_DIR = self.orig
        self.tmp.cleanup()

    def test_save_load_roundtrip(self):
        path = storage.save_ohlcv(self.df, "coinbase", "BTC")
        self.assertTrue(path.exists())
        loaded = storage.load_ohlcv("coinbase", "BTC")
        self.assertIsNotNone(loaded)
        self.assertEqual(loaded["close"].iloc[0], 2.0)

    def test_load_missing_returns_none(self):
        self.assertIsNone(storage.load_ohlcv("coinbase", "XXX"))

    def test_save_empty_raises(self):
        with self.assertRaises(ValueError):
            storage.save_ohlcv(self.df.iloc[0:0], "coinbase", "BTC")


if __name__ == "__main__":
    unittest.main()
