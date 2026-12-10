"""Testes do collector: cache + fallback Yahoo -> Stooq (Etapa 2)."""
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

import data.cache as cache_mod
import data.storage as storage_mod
from data import collector
from data.errors import SourceUnavailable


def _df(source):
    return pd.DataFrame({
        "timestamp": pd.to_datetime(["2026-12-06T10:00:00Z"]),
        "symbol": ["PETR4.SA"], "open": [10.0], "high": [11.0], "low": [9.5],
        "close": [10.5], "volume": [100.0], "source": [source],
    })


class TestCollector(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.orig_cache = cache_mod.CACHE_DIR
        self.orig_raw = storage_mod.RAW_DIR
        cache_mod.CACHE_DIR = Path(self.tmp.name) / "cache"
        storage_mod.RAW_DIR = Path(self.tmp.name) / "raw"

    def tearDown(self):
        cache_mod.CACHE_DIR = self.orig_cache
        storage_mod.RAW_DIR = self.orig_raw
        self.tmp.cleanup()

    @patch("data.collector.yahoo.fetch_ohlcv", side_effect=SourceUnavailable("yahoo fora"))
    @patch("data.collector.brapi.fetch_ohlcv", return_value=_df("brapi"))
    def test_fallback_yahoo_to_brapi(self, mock_brapi, mock_yahoo):
        df, source, cached = collector.collect("PETR4.SA", "stock", use_cache=False)
        self.assertEqual(source, "brapi")
        self.assertFalse(cached)
        self.assertEqual(len(df), 1)

    @patch("data.collector.coinbase.fetch_ohlcv", return_value=_df("coinbase"))
    def test_cache_hit_avoids_refetch(self, mock_cb):
        df1, _, c1 = collector.collect("BTC", "crypto", use_cache=True)
        self.assertFalse(c1)
        df2, _, c2 = collector.collect("BTC", "crypto", use_cache=True)
        self.assertTrue(c2)
        self.assertEqual(mock_cb.call_count, 1)


if __name__ == "__main__":
    unittest.main()
