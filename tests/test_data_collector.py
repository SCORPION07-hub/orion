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
from data.errors import SourceUnavailable, TimeframeMismatch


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
        # Wave 2a (Q2/I-46): o fallback só vale no MESMO timeframe —
        # pedido 1d explícito, Yahoo 1d falha, Brapi 1d serve. O pedido
        # 1h (padrão) com Yahoo fora é recusado (ver TestCollectorQ2).
        df, source, cached = collector.collect(
            "PETR4.SA", "stock", use_cache=False, timeframe="1d")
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


# ---------------------------------------------------------------------------
# Wave 2a — Q2/I-46 + I-63/E15: o fallback NUNCA troca o timeframe em
# silêncio. Padrão: fail-closed (erro explícito). A troca só acontece
# com allow_timeframe_fallback=True e fica registrada em df.attrs.
# Testes escritos ANTES da correção (red-green).
# ---------------------------------------------------------------------------

class TestCollectorQ2(unittest.TestCase):
    # setUp/tearDown próprios (não herdados de TestCollector):
    # o cache e o raw NUNCA apontam para os diretórios reais.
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

    @patch("data.collector.yahoo.fetch_ohlcv",
           side_effect=SourceUnavailable("yahoo fora"))
    @patch("data.collector.brapi.fetch_ohlcv", return_value=_df("brapi"))
    def test_fallback_timeframe_mismatch_fails_closed(
            self, mock_brapi, mock_yahoo):
        # Padrão 1h (Yahoo intraday) -> Brapi só serve 1d: recusa
        # explícita, sem nem chamar o fallback com timeframe errado.
        with self.assertRaisesRegex(TimeframeMismatch, "1h.*1d|1d.*1h"):
            collector.collect("PETR4.SA", "stock", use_cache=False)
        mock_brapi.assert_not_called()

    @patch("data.collector.yahoo.fetch_ohlcv",
           side_effect=SourceUnavailable("yahoo fora"))
    @patch("data.collector.brapi.fetch_ohlcv", return_value=_df("brapi"))
    def test_explicit_fallback_is_recorded(self, mock_brapi, mock_yahoo):
        df, source, cached = collector.collect(
            "PETR4.SA", "stock", use_cache=False, timeframe="1h",
            allow_timeframe_fallback=True)
        self.assertEqual(source, "brapi")
        self.assertFalse(cached)
        meta = df.attrs["orion"]
        self.assertEqual(meta["requested_timeframe"], "1h")
        self.assertEqual(meta["timeframe"], "1d")
        self.assertTrue(meta["timeframe_fallback"])
        self.assertEqual(meta["source"], "brapi")

    @patch("data.collector.yahoo.fetch_ohlcv",
           side_effect=SourceUnavailable("yahoo fora"))
    @patch("data.collector.brapi.fetch_ohlcv", return_value=_df("brapi"))
    def test_same_timeframe_fallback_allowed(self, mock_brapi, mock_yahoo):
        # Pedido 1d explícito: Yahoo 1d falha -> Brapi 1d serve o MESMO
        # timeframe. Troca de fonte registrada, sem troca de timeframe.
        df, source, cached = collector.collect(
            "PETR4.SA", "stock", use_cache=False, timeframe="1d")
        self.assertEqual(source, "brapi")
        mock_brapi.assert_called_once()
        self.assertEqual(mock_brapi.call_args.kwargs.get("interval"), "1d")
        meta = df.attrs["orion"]
        self.assertEqual(meta["requested_timeframe"], "1d")
        self.assertEqual(meta["timeframe"], "1d")
        self.assertFalse(meta["timeframe_fallback"])

    @patch("data.collector.coinbase.fetch_ohlcv")
    def test_cache_is_isolated_by_timeframe(self, mock_cb):
        # Cache de 1h nunca serve um pedido 1d (nem vice-versa).
        mock_cb.side_effect = [_df("coinbase"), _df("coinbase")]
        df1, _, c1 = collector.collect("BTC", "crypto", use_cache=True,
                                       timeframe="1h")
        self.assertFalse(c1)
        df2, _, c2 = collector.collect("BTC", "crypto", use_cache=True,
                                       timeframe="1d")
        self.assertFalse(c2)
        self.assertEqual(mock_cb.call_count, 2)
        self.assertEqual(mock_cb.call_args_list[0].kwargs.get("granularity"),
                         3600)
        self.assertEqual(mock_cb.call_args_list[1].kwargs.get("granularity"),
                         86400)
        self.assertEqual(df1.attrs["orion"]["timeframe"], "1h")
        self.assertEqual(df2.attrs["orion"]["timeframe"], "1d")

    def test_invalid_timeframe_raises(self):
        with self.assertRaisesRegex(ValueError, "timeframe"):
            collector.collect("BTC", "crypto", use_cache=False,
                              timeframe="15min")


if __name__ == "__main__":
    unittest.main()
