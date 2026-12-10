"""Testes do histórico ampliado (Etapa 4) — com mock, sem rede."""
import json
import sys
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from data import history
from data.errors import SourceUnavailable
from data.schemas import standardize


def _candles(start, end, granularity=3600, symbol="BTC", source="coinbase"):
    """Candles sintéticos de start (incluso) até end (excluso)."""
    rows = []
    t = pd.to_datetime(start, utc=True)
    end = pd.to_datetime(end, utc=True)
    i = 0
    while t < end:
        price = 100.0 + i
        rows.append({"timestamp": t, "open": price, "high": price + 1,
                     "low": price - 1, "close": price + 0.5,
                     "volume": 10.0})
        t += pd.Timedelta(seconds=granularity)
        i += 1
    return standardize(pd.DataFrame(rows), symbol, source)


def _df_raw():
    closes = [100.5, 101.5, 102.5, float("nan"), 104.5, 105.5,
              106.5, 107.5, 108.5, 109.5, 100.5]
    base = pd.date_range("2026-11-01", periods=10, freq="1h", tz="UTC")
    df = pd.DataFrame({
        "timestamp": list(base) + [base[3]],  # duplicata
        "symbol": ["BTC"] * 11,
        "open": [c - 0.5 if c == c else float("nan") for c in closes],
        "high": [c + 1.0 if c == c else float("nan") for c in closes],
        "low": [c - 1.0 if c == c else float("nan") for c in closes],
        "close": closes,
        "volume": [10.0, 10.0, 10.0, 10.0, -5.0, 10.0, 10.0, 10.0, 10.0, 10.0, 10.0],
        "source": ["coinbase"] * 11,
    })
    # OHLC inválido na linha 6: high menor que close.
    df.loc[6, "high"] = 100.0
    # Gap: remove as linhas 7 e 8 (faltam 2 horas).
    return df.drop(index=[7, 8]).reset_index(drop=True)


class TestCoinbasePagination(unittest.TestCase):
    @patch("data.history.coinbase.fetch_ohlcv")
    def test_pagination_concatenates_chunks(self, mock_fetch):
        calls = []

        def fake(symbol, granularity=3600, limit=300, start=None, end=None):
            calls.append((start, end))
            return _candles(start, end, granularity, symbol)

        mock_fetch.side_effect = fake
        end = datetime(2026, 12, 6, 12, 0, tzinfo=timezone.utc)
        df = history.fetch_coinbase_history("BTC", granularity=3600,
                                            days=30, end=end, sleep_s=0)
        # 30 dias * 24h = 720 candles, em 3 blocos de 300/300/120.
        self.assertEqual(len(calls), 3)
        self.assertEqual(len(df), 720)
        self.assertEqual(df["timestamp"].iloc[0],
                         pd.Timestamp("2026-11-06 12:00", tz="UTC"))
        self.assertEqual(df["timestamp"].iloc[-1],
                         pd.Timestamp("2026-12-06 11:00", tz="UTC"))
        self.assertFalse(df["timestamp"].duplicated().any())

    @patch("data.history.coinbase.fetch_ohlcv")
    def test_pagination_dedupes_overlap(self, mock_fetch):
        # Blocos sobrepostos em 1 candle: dedupe mantém 1 só.
        # 15 dias = 360h em 2 blocos (300 + 60); cada bloco devolve
        # 1 candle a mais no fim -> 301 + 61 - 1 duplicado = 361.
        def fake(symbol, granularity=3600, limit=300, start=None, end=None):
            return _candles(start, end + pd.Timedelta(hours=1), granularity, symbol)

        mock_fetch.side_effect = fake
        end = datetime(2026, 12, 6, 12, 0, tzinfo=timezone.utc)
        df = history.fetch_coinbase_history("BTC", granularity=3600,
                                            days=15, end=end, sleep_s=0)
        self.assertEqual(len(df), 361)
        self.assertFalse(df["timestamp"].duplicated().any())


class TestIncompleteCandles(unittest.TestCase):
    def test_last_candle_incomplete_is_dropped(self):
        now = datetime(2026, 12, 6, 12, 30, tzinfo=timezone.utc)
        df = _candles("2026-12-06 10:00", "2026-12-06 13:00")
        out, n = history.detect_incomplete_candles(df, 3600, now=now)
        self.assertEqual(n, 1)
        self.assertEqual(len(out), 2)
        self.assertEqual(out["timestamp"].iloc[-1],
                         pd.Timestamp("2026-12-06 11:00", tz="UTC"))

    def test_last_candle_complete_is_kept(self):
        now = datetime(2026, 12, 6, 14, 0, tzinfo=timezone.utc)
        df = _candles("2026-12-06 10:00", "2026-12-06 13:00")
        out, n = history.detect_incomplete_candles(df, 3600, now=now)
        self.assertEqual(n, 0)
        self.assertEqual(len(out), 3)


class TestValidation(unittest.TestCase):
    def test_validate_counts_problems(self):
        df = _df_raw()
        q = history.validate_history(df, 3600, market="crypto")
        self.assertEqual(q["rows_raw"], 9)
        self.assertEqual(q["dropped_duplicates"], 1)
        self.assertEqual(q["dropped_nan_close"], 1)
        self.assertEqual(q["dropped_invalid_ohlc"], 1)
        self.assertEqual(q["dropped_negative_volume"], 1)
        self.assertEqual(q["n_gaps"], 1)
        self.assertEqual(q["missing_periods"], 2)

    def test_daily_b3_weekend_is_not_a_gap(self):
        # Sexta 04/12 -> segunda 07/12: 3 dias, normal para B3.
        ts = pd.to_datetime(["2026-12-03", "2026-12-04", "2026-12-07"],
                            utc=True)
        df = pd.DataFrame({
            "timestamp": ts, "symbol": ["PETR4"] * 3,
            "open": [40.0] * 3, "high": [41.0] * 3, "low": [39.0] * 3,
            "close": [40.5] * 3, "volume": [10.0] * 3, "source": ["brapi"] * 3,
        })
        q = history.validate_history(df, 86400, market="stock")
        self.assertEqual(q["n_gaps"], 0)

    def test_daily_b3_long_gap_is_flagged(self):
        # Sexta 04/12 -> sexta 11/12: faltam ~4 pregões.
        ts = pd.to_datetime(["2026-12-04", "2026-12-11"], utc=True)
        df = pd.DataFrame({
            "timestamp": ts, "symbol": ["PETR4"] * 2,
            "open": [40.0] * 2, "high": [41.0] * 2, "low": [39.0] * 2,
            "close": [40.5] * 2, "volume": [10.0] * 2, "source": ["brapi"] * 2,
        })
        q = history.validate_history(df, 86400, market="stock")
        self.assertEqual(q["n_gaps"], 1)
        self.assertEqual(q["missing_periods"], 4)

    def test_clean_history_drops_bad_rows(self):
        df = _df_raw()
        now = datetime(2026, 12, 6, 12, 0, tzinfo=timezone.utc)
        out, q = history.clean_history(df, 3600, market="crypto", now=now)
        # 9 brutas: a duplicata remove a linha com NaN (keep="last"),
        # sobram 1 OHLC inválido e 1 volume negativo -> 6 limpas.
        self.assertEqual(q["rows_clean"], 6)
        self.assertEqual(len(out), 6)
        self.assertFalse(out["close"].isna().any())
        self.assertFalse(out["timestamp"].duplicated().any())


class TestB3Fallback(unittest.TestCase):
    @patch("data.history.yahoo.fetch_ohlcv")
    @patch("data.history.brapi.fetch_ohlcv")
    def test_brapi_success_is_price_only(self, mock_brapi, mock_yahoo):
        mock_brapi.return_value = _candles("2026-12-01", "2026-12-03",
                                           86400, "PETR4", "brapi")
        df, source, prov = history.fetch_b3_history("PETR4")
        self.assertEqual(source, "brapi")
        self.assertEqual(prov, history.PROVENTOS_PRICE_ONLY)
        mock_yahoo.assert_not_called()

    @patch("data.history.yahoo.fetch_ohlcv")
    @patch("data.history.brapi.fetch_ohlcv")
    def test_brapi_failure_falls_back_to_yahoo_adjusted(
            self, mock_brapi, mock_yahoo):
        mock_brapi.side_effect = SourceUnavailable("Sem chave para HGLG11")
        mock_yahoo.return_value = _candles("2026-12-01", "2026-12-03",
                                           86400, "HGLG11", "yahoo")
        df, source, prov = history.fetch_b3_history("HGLG11")
        self.assertEqual(source, "yahoo")
        self.assertEqual(prov, history.PROVENTOS_ADJUSTED)
        mock_yahoo.assert_called_once()
        # Yahoo exige o sufixo .SA; a Brapi não.
        self.assertEqual(mock_yahoo.call_args.args[0], "HGLG11.SA")
        self.assertTrue(mock_yahoo.call_args.kwargs.get("adjusted"))


class TestSaveLoad(unittest.TestCase):
    def test_save_load_roundtrip(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            with patch.object(history, "HISTORY_DIR", Path(tmp)):
                df = _candles("2026-12-01", "2026-12-03", 86400, "PETR4", "brapi")
                quality = history.validate_history(df, 86400, market="stock")
                csv_path, manifest_path = history.save_history(
                    df, "brapi", "PETR4", "1d", quality,
                    history.PROVENTOS_PRICE_ONLY, granularity_seconds=86400)
                self.assertTrue(csv_path.exists())
                manifest = json.loads(manifest_path.read_text())
                self.assertEqual(manifest["symbol"], "PETR4")
                self.assertEqual(manifest["source"], "brapi")
                self.assertEqual(manifest["timeframe"], "1d")
                self.assertEqual(manifest["rows"], 2)
                self.assertEqual(manifest["proventos"], "price_only")
                loaded, loaded_manifest = history.load_history(
                    "brapi", "PETR4", "1d")
                self.assertEqual(len(loaded), 2)
                self.assertEqual(loaded_manifest["symbol"], "PETR4")


if __name__ == "__main__":
    unittest.main()
