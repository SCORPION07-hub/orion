"""Testes do cache de 15 minutos (Etapa 2)."""
import sys
import tempfile
import unittest
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

import data.cache as cache_mod
from data import cache


class TestCache(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.orig = cache_mod.CACHE_DIR
        cache_mod.CACHE_DIR = Path(self.tmp.name)
        self.df = pd.DataFrame({
            "timestamp": pd.to_datetime(["2026-12-06T10:00:00Z"]),
            "symbol": ["BTC"], "open": [1.0], "high": [1.0], "low": [1.0],
            "close": [1.0], "volume": [1.0], "source": ["coinbase"],
        })

    def tearDown(self):
        cache_mod.CACHE_DIR = self.orig
        self.tmp.cleanup()

    def test_set_get_fresh(self):
        cache.set_cached("k1", self.df)
        got = cache.get_cached("k1")
        self.assertIsNotNone(got)
        self.assertEqual(len(got), 1)

    def test_miss_returns_none(self):
        self.assertIsNone(cache.get_cached("inexistente"))

    def test_keys_isolated(self):
        cache.set_cached("a", self.df)
        self.assertIsNone(cache.get_cached("b"))


if __name__ == "__main__":
    unittest.main()
