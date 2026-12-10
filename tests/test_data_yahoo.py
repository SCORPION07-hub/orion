"""Testes da fonte Yahoo (Etapa 2) — com mock, sem rede."""
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from data import yahoo
from data.errors import SourceUnavailable


class FakeResp:
    def __init__(self, status_code=200, payload=None):
        self.status_code = status_code
        self._payload = payload

    def json(self):
        return self._payload


class TestYahoo(unittest.TestCase):
    @patch("data.yahoo.http.get")
    def test_fetch_parses_chart(self, mock_get):
        mock_get.return_value = FakeResp(200, {
            "chart": {"result": [{
                "timestamp": [1700000000, 1700003600],
                "indicators": {"quote": [{
                    "open": [10.0, 10.5], "high": [11.0, 11.0],
                    "low": [9.5, 10.0], "close": [10.5, 10.8],
                    "volume": [100, 120],
                }]},
            }]},
        })
        df = yahoo.fetch_ohlcv("PETR4.SA")
        self.assertEqual(len(df), 2)
        self.assertEqual(df["close"].iloc[-1], 10.8)
        self.assertEqual(df["source"].iloc[0], "yahoo")

    @patch("data.yahoo.http.get")
    def test_adjusted_uses_adjclose(self, mock_get):
        mock_get.return_value = FakeResp(200, {
            "chart": {"result": [{
                "timestamp": [1700000000, 1700003600],
                "indicators": {
                    "quote": [{
                        "open": [10.0, 10.5], "high": [11.0, 11.0],
                        "low": [9.5, 10.0], "close": [10.5, 10.8],
                        "volume": [100, 120],
                    }],
                    "adjclose": [{"adjclose": [10.0, 10.2]}],
                },
            }]},
        })
        df = yahoo.fetch_ohlcv("HGLG11.SA", adjusted=True)
        self.assertEqual(df["close"].tolist(), [10.0, 10.2])

    @patch("data.yahoo.http.get")
    def test_adjusted_scales_ohlc_by_same_factor(self, mock_get):
        # Fator linha 0: 10,0/10,5. Linha 1: 10,2/10,8.
        # OHLC ajustado mantém high >= max(open, close) etc.
        mock_get.return_value = FakeResp(200, {
            "chart": {"result": [{
                "timestamp": [1700000000, 1700003600],
                "indicators": {
                    "quote": [{
                        "open": [10.0, 10.5], "high": [11.0, 11.0],
                        "low": [9.5, 10.0], "close": [10.5, 10.8],
                        "volume": [100, 120],
                    }],
                    "adjclose": [{"adjclose": [10.0, 10.2]}],
                },
            }]},
        })
        df = yahoo.fetch_ohlcv("HGLG11.SA", adjusted=True)
        self.assertAlmostEqual(df["open"].iloc[0], 10.0 * 10.0 / 10.5, places=4)
        self.assertAlmostEqual(df["high"].iloc[0], 11.0 * 10.0 / 10.5, places=4)
        self.assertAlmostEqual(df["low"].iloc[1], 10.0 * 10.2 / 10.8, places=4)
        self.assertEqual(df["volume"].tolist(), [100, 120])

    @patch("data.yahoo.http.get")
    def test_default_uses_raw_close(self, mock_get):
        mock_get.return_value = FakeResp(200, {
            "chart": {"result": [{
                "timestamp": [1700000000, 1700003600],
                "indicators": {
                    "quote": [{
                        "open": [10.0, 10.5], "high": [11.0, 11.0],
                        "low": [9.5, 10.0], "close": [10.5, 10.8],
                        "volume": [100, 120],
                    }],
                    "adjclose": [{"adjclose": [10.0, 10.2]}],
                },
            }]},
        })
        df = yahoo.fetch_ohlcv("HGLG11.SA")
        self.assertEqual(df["close"].tolist(), [10.5, 10.8])

    @patch("data.yahoo.http.get")
    def test_empty_raises(self, mock_get):
        mock_get.return_value = FakeResp(200, {"chart": {"result": []}})
        with self.assertRaises(SourceUnavailable):
            yahoo.fetch_ohlcv("PETR4.SA")


if __name__ == "__main__":
    unittest.main()
