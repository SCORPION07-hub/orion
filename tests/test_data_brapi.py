"""Testes do fallback Brapi (Etapa 2) — com mock, sem rede."""
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from data import brapi
from data.errors import SourceUnavailable


class FakeResp:
    def __init__(self, status_code=200, payload=None):
        self.status_code = status_code
        self._payload = payload

    def json(self):
        return self._payload


class TestBrapi(unittest.TestCase):
    @patch("data.brapi.http.get")
    def test_fetch_parses_history(self, mock_get):
        mock_get.return_value = FakeResp(200, {
            "results": [{"historicalDataPrice": [
                {"date": 1700000000, "open": 10.0, "high": 11.0,
                 "low": 9.5, "close": 10.5, "volume": 100},
                {"date": 1700086400, "open": 10.5, "high": 11.0,
                 "low": 10.0, "close": 10.8, "volume": 120},
            ]}],
        })
        df = brapi.fetch_ohlcv("PETR4.SA")
        self.assertEqual(len(df), 2)
        self.assertEqual(df["close"].iloc[-1], 10.8)
        self.assertEqual(df["source"].iloc[0], "brapi")

    @patch("data.brapi.http.get")
    def test_error_payload_raises(self, mock_get):
        mock_get.return_value = FakeResp(200, {
            "error": True, "message": "Token não fornecido",
        })
        with self.assertRaises(SourceUnavailable):
            brapi.fetch_ohlcv("HGLG11.SA")


if __name__ == "__main__":
    unittest.main()
