"""Testes do fallback Stooq (Etapa 2) — com mock, sem rede."""
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from data import stooq


class FakeResp:
    def __init__(self, status_code=200, text=""):
        self.status_code = status_code
        self.text = text


class TestStooq(unittest.TestCase):
    @patch("data.stooq.http.get")
    def test_fetch_parses_csv(self, mock_get):
        mock_get.return_value = FakeResp(200,
            "Date,Open,High,Low,Close,Volume\n"
            "2026-12-05,10.0,11.0,9.5,10.5,100\n"
            "2026-12-06,10.5,11.0,10.0,10.8,120\n")
        df = stooq.fetch_ohlcv("PETR4.SA")
        self.assertEqual(len(df), 2)
        self.assertEqual(df["close"].iloc[-1], 10.8)
        self.assertEqual(df["source"].iloc[0], "stooq")


if __name__ == "__main__":
    unittest.main()
