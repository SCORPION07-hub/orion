"""Testes da fonte Coinbase (Etapa 2) — com mock, sem rede."""
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from data import coinbase
from data.errors import InvalidSymbol, RateLimited, SourceUnavailable


class FakeResp:
    def __init__(self, status_code=200, payload=None):
        self.status_code = status_code
        self._payload = payload

    def json(self):
        return self._payload


class TestCoinbase(unittest.TestCase):
    @patch("data.coinbase.http.get")
    def test_fetch_parses_candles(self, mock_get):
        # [time, low, high, open, close, volume]
        mock_get.return_value = FakeResp(200, [
            [1700000000, 99.0, 101.0, 100.0, 100.5, 10.0],
            [1700003600, 100.0, 102.0, 100.5, 101.5, 12.0],
        ])
        df = coinbase.fetch_ohlcv("BTC")
        self.assertEqual(len(df), 2)
        self.assertEqual(df["close"].iloc[-1], 101.5)
        self.assertEqual(df["source"].iloc[0], "coinbase")

    def test_invalid_symbol(self):
        with self.assertRaises(InvalidSymbol):
            coinbase.fetch_ohlcv("XXX")

    @patch("data.coinbase.http.get")
    def test_empty_raises(self, mock_get):
        mock_get.return_value = FakeResp(200, [])
        with self.assertRaises(SourceUnavailable):
            coinbase.fetch_ohlcv("BTC")


if __name__ == "__main__":
    unittest.main()
